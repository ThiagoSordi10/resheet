# Project Research Summary

**Project:** resheet — spreadsheet calculation engine with terminal REPL
**Domain:** DAG-based formula engine, compiler fundamentals (parsing + evaluation), terminal REPL
**Researched:** 2026-04-13
**Confidence:** HIGH

## Executive Summary

resheet is a learning project aimed at implementing the core CS concepts behind spreadsheet engines from scratch: a hand-rolled recursive-descent formula parser, a directed acyclic graph (DAG) for dependency tracking, topological-sort-driven recalculation, and cycle detection. The research is unambiguous: Python 3.12+ is the right language because the algorithm is the product — Python's low syntactic noise keeps the implementation intent visible while `prompt_toolkit` and `rich` cover terminal UX. The architecture mirrors production engines like HyperFormula: a strict pipeline of Cell Model → Formula Parser → DAG → Evaluator → REPL, where each layer is independently testable and no shortcuts bleed between them.

The recommended build order is bottom-up, matching the dependency hierarchy. You cannot implement the evaluator before the DAG, and you cannot build the DAG before the parser produces a dependency list. Every component has a well-documented construction pattern; the only genuinely hard problems are correctness invariants in the DAG: stale edges after formula overwrites, correct multi-level dirty propagation, and cycle detection integrated into the recalculation loop (not bolted on separately). These must be designed correctly the first time — retrofitting the DAG data model after the evaluator is wired in is expensive.

The primary risk is premature shortcuts that feel harmless but corrupt correctness: storing cell references as plain strings (loses absolute/relative distinction), expanding ranges at parse time (diverges from DAG dependency list), running cycle detection as a separate pass (misses indirect cycles), and serializing computed values instead of formula strings (kills the DAG on reload). All of these are preventable with a clear data model and a test-as-you-build discipline. The project has a natural v2 extension: an LLM agent layer that calls `sheet.set_cell()` / `sheet.get_cell()` — the Python stack makes this frictionless.

---

## Key Findings

### Recommended Stack

Python 3.12+ is the unanimous choice for this learning project. Structural pattern matching (`match` on AST node types) makes the evaluator clean and readable. The entire dependency stack is minimal: `prompt_toolkit` 3.x for the REPL input loop, `rich` 13.x for grid rendering and error display, and `pytest` 8.x for tests. Both the parser and the DAG are hand-rolled — these are the learning objectives, not things to delegate to libraries. `networkx` and `lark` are useful only as validation references in tests, not as runtime dependencies.

**Core technologies:**
- Python 3.12+: runtime — structural pattern matching, low noise, fast iteration, native LLM integration for v2
- Hand-rolled recursive-descent parser: formula parsing — this IS the learning objective; do not skip with a library
- Hand-rolled DAG: dependency tracking + topo sort + cycle detection — same reasoning; Kahn's algorithm is ~30 lines
- `prompt_toolkit` 3.x: REPL input — readline, history, key bindings, syntax highlighting hooks
- `rich` 13.x: output rendering — zero-config grid display, colored errors, table formatting
- `pytest` 8.x: testing — formula evaluation correctness is the primary QA surface
- JSON (stdlib): persistence — cells are a dict; JSON is human-readable and trivially debuggable

### Expected Features

The feature dependency tree is strictly ordered. The cell model must exist before the parser; the parser before the DAG; the DAG before the evaluator. Features that skip rungs in this hierarchy are not implementable.

**Must have (table stakes):**
- Cell model (address to value) — the fundamental unit; everything depends on it
- Formula input with `=` prefix — universal spreadsheet convention
- Expression evaluation (arithmetic, comparison, logical operators) — formulas must compute
- Direct cell references (A1) and range references (A1:B3) — inter-cell computation and aggregation
- Absolute references ($A$1, A$1, $A1) — model as typed struct from day one, even if v1 treats all as absolute
- Dependency graph (DAG) with topological sort recalculation — the stated core value
- Circular reference detection reporting `#CIRC!` on all members of the cycle
- Error types: `#DIV/0!`, `#REF!`, `#NAME?`, `#VALUE!`, `#CIRC!` with propagation through formula chains
- Core functions: SUM, IF, AVERAGE, MIN, MAX, COUNT — covers ~80% of real usage
- REPL: set cell, get cell, view formula, print grid

**Should have (differentiators / learning value):**
- Recalculation trace/debug mode — shows topo-sort evaluation order; this is the learning payoff
- Dependency graph visualization in terminal (ASCII or DOT) — makes the DAG tangible
- REPL watch mode — auto-prints affected cells after each change; shows DAG in action live
- Persistence: save/load as JSON (formulas, not computed values)
- String functions (LEN, LEFT, RIGHT, UPPER, LOWER, TRIM) and logical functions (AND, OR, NOT, IFERROR)
- Sheet-level stats command (count cells, formula cells, error cells)

**Defer (v2+):**
- Named ranges / variables — requires symbol table alongside cell table
- VLOOKUP / INDEX+MATCH — meaningful algorithmic work; good phase 3+ candidate
- Multiple sheets (Sheet2!A1) — significant namespace and DAG complexity
- Volatile functions (NOW, RAND) — require always-dirty special treatment in DAG
- Array formulas / spill — requires engine mastery first
- Web/GUI interface, Excel xlsx import, cell formatting — out of scope entirely

### Architecture Approach

The architecture is a strict five-stage pipeline: Cell Model → Formula Parser → DAG → Evaluator + Interpreter → REPL. Each stage is purely functional relative to the prior one. The Formula Parser produces two outputs simultaneously: an AST and a flat dependency list of referenced cell addresses. The DAG consumes the address list to build edges before evaluation starts — this is a non-obvious but critical design decision. The AST is stored permanently on each `FormulaVertex`; the computed value is only a cache. On formula overwrite, old edges are removed via a dual-map structure (`precedents` + `dependents`) before new edges are added. Topological sort (Kahn's algorithm recommended for v1) drives recalculation and cycle detection in a single pass.

**Major components:**
1. Cell Model (`cell.py`) — `CellAddress`, `CellValue` discriminated union, `FormulaVertex / ValueVertex / EmptyVertex`, address map; all other components depend on this
2. Formula Parser (`parser.py` + `ast_nodes.py`) — lexer + recursive-descent parser emitting `{ ast, deps: [CellAddress] }`; purely functional, no runtime dependencies
3. DAG (`dag.py`) — directed graph with dual-map adjacency; Kahn's BFS for topo sort; cycle members identified as cells with remaining in-degree > 0 after BFS
4. Evaluator + Interpreter (`evaluator.py`, `interpreter.py`, `functions.py`) — walks sorted vertices; AST switch dispatch; `CellValue` discriminated union propagates errors without coercion
5. Sheet orchestrator (`sheet.py`) — public API: `set_cell()`, `get_cell()`; coordinates parse → DAG → eval pipeline
6. REPL (`repl/repl.py`, `repl/display.py`) — thin `prompt_toolkit` wrapper; all logic lives in engine layer below
7. Persistence (`persistence/io.py`) — JSON serialization of formula strings (never computed values); full recalc pass on load

### Critical Pitfalls

1. **Stale edges after formula overwrite** — model DAG as dual-map (`precedents[cell]` + `dependents[cell]`); on formula change, remove old edges before adding new ones; test: set A1=B1+1, then A1=5, then edit B1 — assert A1 does NOT recalculate
2. **Cycle detection disconnected from evaluator** — use Kahn's algorithm as the canonical recalculation driver; cells with remaining in-degree > 0 after BFS are cycle members; no separate detection pass needed
3. **Operator precedence implemented flat left-to-right** — define the precedence table before writing a single line of parser code; test `2+3*4=14`, `2^3^2=512`, `-2^2=-4`
4. **Cell reference stored as plain string** — model as `{col, row, col_absolute, row_absolute}` struct from day one; v1 can treat all as absolute but the struct must be correct
5. **Single-level dirty propagation** — derive full transitive dependent set via BFS/DFS from changed cells, sort topologically, evaluate in order; test: A1=1, B1=A1+1, C1=B1+1, D1=C1+1, change A1=10, assert D1=13
6. **Persistence saves computed values not formulas** — serialize raw formula string; re-derive values via full recalc on load

---

## Implications for Roadmap

Based on research, suggested phase structure:

### Phase 1: Cell Model and Coordinate System

**Rationale:** Every other component depends on `CellAddress`, `CellValue`, and `Vertex` types. Zero logic at this stage — pure data structures. Must be correct before anything else is written.
**Delivers:** Typed cell addresses (col, row as ints), `CellValue` discriminated union (Number | String | Bool | Error), `FormulaVertex / ValueVertex / EmptyVertex` types, `a1_to_index` / `index_to_a1` canonical converters, address map (the cell store).
**Addresses:** Cell model (table stakes), absolute reference struct (pitfall P4 prevention), batch mutation API shape (pitfall P12 prevention).
**Avoids:** Off-by-one between internal indices and A1 notation (P13) — canonical conversion functions established here.

### Phase 2: Formula Parser (Lexer + Recursive Descent)

**Rationale:** Parser is purely functional with no runtime dependencies — perfect for isolated TDD. Must produce both AST and dependency list. Operator precedence must be defined before writing any parser code.
**Delivers:** Tokenizer handling numbers, strings, cell refs (A1/$A$1/A$1/$A1), ranges (A1:B3), operators, function names, with correct whitespace handling and `AA1` vs `AA(` disambiguation. Recursive-descent parser producing `{ ast: AstNode, deps: [CellAddress] }`. AST node types covering all formula constructs.
**Uses:** Python 3.12 structural pattern matching for evaluator later; `ast_nodes.py` dataclasses.
**Avoids:** Flat left-to-right precedence (P3), cell ref as plain string (P4), range expansion at parse time (P5), whitespace rejection (P8), string literal tokenization (P9), cell ref vs. function name ambiguity (P10).

### Phase 3: Dependency Graph (DAG)

**Rationale:** Hardest component to debug once coupled with evaluator. Must be exhaustively tested in isolation. Kahn's algorithm unifies topo sort and cycle detection in one pass.
**Delivers:** Directed graph with dual-map adjacency (precedents + dependents). `setFormulaToCell(addr, ast, deps)` that removes old edges and adds new ones atomically. `getTopSorted()` via Kahn's BFS returning `{ sorted: [Vertex], cycled: [[Vertex]] }`. Dirty tracking with transitive propagation. Batch mutation support (accept set of changed cells, one topo sort pass).
**Implements:** DAG architecture component; dual-map dependency tracking from HyperFormula reference.
**Avoids:** Stale edges on overwrite (P1), cycle detection disconnected from evaluator (P2), single-level dirty propagation (P6), batch mutations triggering N independent recalcs (P12).

### Phase 4: Evaluator, Interpreter, and Function Registry

**Rationale:** Wire DAG output to value computation. Once parser and DAG are solid, evaluator is straightforward — walk sorted vertices, dispatch on AST node type, propagate errors via discriminated union.
**Delivers:** `Evaluator.run(dag)` for full recalculation. `Evaluator.partialRun(dirty_set)` for incremental recalc. `Interpreter.evaluate(ast, cell_resolver)` with switch dispatch on node type. `CellValue` error propagation (arithmetic on Error returns Error). Function registry: SUM, IF, AVERAGE, MIN, MAX, COUNT. Error types: `#REF`, `#VALUE`, `#DIV/0`, `#CIRC`, `#NAME?`.
**Avoids:** Error values coerced to zero or null (P7).

### Phase 5: REPL, Persistence, and Debug Features

**Rationale:** Thin layer on top of the engine. REPL is command dispatch + grid rendering; all logic lives below. Persistence must serialize formula strings, never computed values.
**Delivers:** `prompt_toolkit` REPL loop with command dispatch (set cell, get cell, view formula, print grid). `rich`-based ASCII grid renderer. Input classification rules (= prefix => formula, number pattern => numeric, else => string; function names normalized to uppercase). JSON save/load serializing formula strings with full recalc pass on load. Recalculation trace/debug mode showing topo-sort evaluation order.
**Uses:** `prompt_toolkit` 3.x, `rich` 13.x, JSON stdlib.
**Avoids:** REPL input classification ambiguity (P11), persistence saving computed values (P14), `#CIRC` reported on wrong cell (P15).

### Phase Ordering Rationale

- Bottom-up dependency hierarchy: Cell Model → Parser → DAG → Evaluator → REPL is the only valid build order; each phase depends strictly on the prior one
- Parser before DAG because the DAG requires typed `CellAddress` objects from the parser's dependency list — the data model contract must be fixed first
- DAG before Evaluator because the evaluator drives recalculation via the sorted vertex list — there is no evaluator without a working topo sort
- REPL last because it is a thin display wrapper; building it earlier would require stubbing the engine and then re-wiring
- Persistence grouped with the REPL phase because it requires the full cell model and formula storage contract established in Phases 1-2

### Research Flags

Phases with standard patterns (skip research-phase):
- **Phase 1 (Cell Model):** Data structures only; well-documented in any CS curriculum
- **Phase 2 (Parser):** Recursive-descent parsing with Pratt/precedence climbing is a standard pattern; "Crafting Interpreters" Ch. 17 is a complete reference
- **Phase 3 (DAG):** Kahn's algorithm is textbook (Kahn 1962, CLRS Ch. 22); HyperFormula source code provides a verified reference implementation
- **Phase 4 (Evaluator):** AST walker pattern is standard; error propagation via discriminated union is straightforward once the union type exists
- **Phase 5 (REPL):** `prompt_toolkit` and `rich` are well-documented; persistence is trivial JSON round-trip

No phases require `/gsd-research-phase` during planning — all patterns are well-documented and the HyperFormula reference implementation provides ground truth for any ambiguous design decision.

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Language comparison is clear; `prompt_toolkit` + `rich` are established; no external search needed to validate |
| Features | HIGH | Spreadsheet engine design is a mature domain; ECMA-376 and HyperFormula provide authoritative feature reference |
| Architecture | HIGH | HyperFormula source code verified; all structural claims grounded in reference implementation |
| Pitfalls | HIGH | Compiler/runtime fundamentals; pitfalls sourced from ECMA-376, Crafting Interpreters, Kahn 1962, and HyperFormula |

**Overall confidence: HIGH**

### Gaps to Address

- **Volatile functions (NOW, RAND):** Intentionally deferred. They require always-dirty treatment in the DAG (bypass topo sort, recalculate on every pass). Document as a known gap in Phase 3 design; add a `volatile` flag to `FormulaVertex` as a stub.
- **Named ranges:** Not researched in depth. Requires a symbol table alongside the cell address map. Low priority for v1 but design the `sheet.py` API with this extension in mind (e.g., `resolve_name(name)` hook).
- **Multi-letter column references (AA, AB, ZZ, AAA):** The lexer disambiguation rule is specified, but the column-letter-to-number conversion for columns beyond Z needs a tested utility function in Phase 1.

---

## Sources

### Primary (HIGH confidence)
- HyperFormula source code (Handsontable, open source TypeScript) — DAG architecture, dual-map dependency tracking, Tarjan/Kahn topo sort, vertex types, evaluator/interpreter split
- ECMA-376 Office Open XML standard, Section 18.17 — formula evaluation semantics, error propagation, operator precedence
- Kahn, A.B., "Topological Sorting of Large Networks" (1962) — canonical topo sort algorithm
- CLRS Chapter 22 — graph algorithms reference

### Secondary (MEDIUM confidence)
- Bob Nystrom, "Crafting Interpreters", Chapter 17 — Pratt parser with precedence table; recursive-descent implementation patterns
- Vaughan Pratt, "Top Down Operator Precedence" (1973) — original precedence climbing paper
- Sestoft, Peter, "Software Engineering for Spreadsheets" (2012) — spreadsheet engine design patterns

### Tertiary (LOW confidence)
- Training data / general knowledge — language comparison matrix; `prompt_toolkit` and `rich` library characteristics (external search unavailable at research time)

---
*Research completed: 2026-04-13*
*Ready for roadmap: yes*
