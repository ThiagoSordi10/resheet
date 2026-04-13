# Architecture Patterns

**Domain:** Spreadsheet calculation engine with terminal REPL
**Researched:** 2026-04-13
**Reference implementation:** HyperFormula (TypeScript, open source, source code verified)
**Confidence:** HIGH for all structural claims

---

## Component Overview

Five components, strict pipeline order. They are layered, not coupled. The REPL is always last.

| Component | Responsibility | Inputs | Outputs |
|-----------|---------------|--------|---------|
| REPL | Parse commands, render grid | stdin | stdout |
| Cell Content Parser | Classify input as formula vs. typed value | Raw string | `Formula` or `Value` |
| Formula Parser | Lex + parse formula → AST + dep list | `=...` string | `{ ast, deps: CellAddress[] }` |
| Cell Model / Vertices | Store cell state | Mutations | Readable vertex state |
| DAG | Track dependencies, topological sort, dirty propagation | Vertex + edge mutations | Sorted vertex list, cycle sets |
| Evaluator | Walk sorted vertices, call interpreter | Sorted vertices | `Map<CellAddress, CellValue>` |
| AST Interpreter | Recursive AST evaluation | `AstNode`, DAG read | `CellValue` |
| Function Registry | SUM, IF, etc. | Procedure call + args | `CellValue` |

---

## Data Flow (write path)

```
User: "A1 = =SUM(B1:B3)"
  → CellContentParser → CellContent.Formula
  → FormulaParser     → { ast: ProcedureAst(SUM, RangeAst(B1:B3)), deps: [B1,B2,B3] }
  → DAG.setFormulaToCell(A1, ast, deps)
       adds FormulaVertex at A1
       adds edges A1→B1, A1→B2, A1→B3
       marks A1 dirty
  → DAG.getTopSorted() → [B1, B2, B3, A1]
  → Evaluator.run([B1,B2,B3,A1])
       getCellValue(B1)→10, B2→20, B3→30
       SUM([10,20,30])→60
       FormulaVertex(A1).cachedValue = 60
  → REPL renders A1=60
```

---

## Key Architectural Decisions

### 1. Dependency extraction happens at parse time, not evaluation time

The formula parser produces TWO outputs: an AST **and** a flat list of all referenced cell addresses (all branches of IF, all sides of operators). The DAG consumes the address list to build edges before evaluation ever starts.

This is non-obvious but critical — the DAG must know all dependencies statically before running the evaluator.

### 2. The AST is permanent; the computed value is a cache

`FormulaVertex` stores both `ast` (source of truth, never discarded) and `cachedValue` (recomputed on dirty). Storing only the computed value breaks recalculation. Serialization must save the formula string, not the computed value.

### 3. Topological sort via Kahn's or Tarjan's SCC

HyperFormula uses iterative Tarjan's SCC — one pass gives both topological sort AND cycle detection. Output: `{ sorted: Vertex[], cycled: Vertex[][] }`. Cycled vertices receive `#CIRCULAR` error; sorted vertices are evaluated in order.

For v1: Kahn's algorithm (BFS-based topo sort) is simpler to implement and equally correct. Cells with remaining in-degree > 0 after BFS completes are cycle members.

### 4. Dirty tracking for partial recalculation

Full recalculation on every change is O(all formula cells). Dirty tracking propagates through reverse edges and only re-evaluates the affected subgraph. This is not just an optimization — it's the correct behavior of a spreadsheet engine.

---

## Recommended Build Order

**Phase 1 — Cell Model**
Data structures only: `CellAddress`, `CellValue` union, `FormulaVertex / ValueVertex / EmptyVertex`, address map. No logic. Everything else depends on this.

**Phase 2 — Formula Parser**
Purely functional, no runtime deps. Lexer → recursive-descent parser → AST + dependency list. Test in isolation with expected AST shapes. Grammar must encode operator precedence in production rule hierarchy (deeper rule = tighter binding).

**Phase 3 — Dependency Graph**
Directed graph with sparse adjacency. Forward edges (A depends on B) + reverse edges (who depends on A, for dirty propagation). Topological sort + cycle detection. Test exhaustively in isolation — hardest component to debug once coupled.

**Phase 4 — Evaluator + Interpreter**
Wire together: `Evaluator.run(dag)` full recalc, `Evaluator.partialRun(dirty)` targeted recalc. `Interpreter.evaluate(ast)` dispatches on node type. Cell refs resolved via `dag.getCellValue()`. Implement SUM, IF, AVG, MIN, MAX. Error types: `#REF`, `#VALUE`, `#DIV/0`, `#CIRCULAR`.

**Phase 5 — REPL**
Thin wrapper. Calls `engine.setCellContents()` and `engine.getCellValue()`. Command parsing, grid renderer, persistence (JSON serialization of vertex map). All logic lives below.

---

## Suggested Project Structure

```
resheet/
  engine/
    cell.py         # CellAddress, CellValue union, Vertex types
    parser.py       # Lexer + recursive descent → AST + dep list
    ast_nodes.py    # AST node dataclasses
    dag.py          # Dependency graph, topo sort, cycle detection
    evaluator.py    # Walk sorted vertices → values
    interpreter.py  # Recursive AST evaluation
    functions.py    # SUM, IF, AVERAGE, MIN, MAX, COUNT
    sheet.py        # Orchestrates: parse → dag → eval (public API)
  repl/
    repl.py         # prompt_toolkit loop + command dispatch
    display.py      # rich-based grid renderer
  persistence/
    io.py           # JSON save/load (formulas, not values)
  tests/
    test_parser.py
    test_dag.py
    test_evaluator.py
    test_sheet.py
```

---

## Anti-Patterns to Avoid

1. **Detecting circular refs via stack overflow** — use Kahn's/Tarjan's before any evaluation
2. **Re-parsing formula strings on recalculate** — parse once, store AST permanently
3. **Full recalculation on every change** — dirty tracking is correctness, not just optimization
4. **Parser calling evaluator during parsing** — keep them decoupled; parser emits pure data structures
5. **Discarding AST after first evaluation** — `cachedValue` is ephemeral; AST is permanent
6. **Stale edges after formula overwrite** — use dual-map (precedents + dependents); clean both maps on mutation

---

## HyperFormula Reference (source code verified)

- **Parser:** Chevrotain LL(k), `maxLookahead: 7`. Operator precedence in grammar rule hierarchy.
- **DAG:** Sparse array adjacency. Vertex types: `FormulaVertex`, `ValueVertex`, `EmptyCellVertex`, `RangeVertex`, `ParsingErrorVertex`. `dirtyAndVolatileNodeIds` tracks cells needing recomputation.
- **TopSort:** Iterative Tarjan (avoids call stack overflow on large sheets). Three states: `ON_STACK → PROCESSED → POPPED`.
- **Evaluator:** `run()` = full recalc. `partialRun(vertices)` = dirty-only with value comparison to halt propagation.
- **Interpreter:** Switch dispatch on `AstNode.type`. Range values wrapped as `SimpleRangeValue` (2D matrix).

---

## Sources

- HyperFormula source code (Handsontable, open source TypeScript)
- ECMA-376 Office Open XML standard, Section 18.17
- Kahn (1962), "Topological Sorting of Large Networks"
- CLRS Chapter 22 (graph algorithms)
