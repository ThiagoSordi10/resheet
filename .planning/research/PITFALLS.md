# Domain Pitfalls: Spreadsheet / Formula Engine

**Domain:** DAG-based spreadsheet calculation engine with formula parser and terminal REPL
**Researched:** 2026-04-13
**Confidence:** HIGH (compiler/runtime fundamentals, well-established literature)

---

## Critical Pitfalls

---

### Pitfall 1: Stale Edge Sets After Cell Deletion or Overwrite

**What goes wrong:** When A1 changes from `=B1+C1` to `42`, the old dependency edges (A1→B1, A1→C1) are not removed from the DAG. B1 and C1 still think A1 depends on them. Future edits to B1 trigger recalculation of A1 even though it's now a literal. The graph accumulates phantom edges indefinitely.

**Prevention:**
- Model the DAG as two structures: `dependents[cell]` (who depends on this cell) and `precedents[cell]` (what this cell reads).
- On formula change: (1) iterate `precedents[cell]`, remove `cell` from each precedent's `dependents`; (2) reparse new formula; (3) rebuild `precedents[cell]` and re-add to each new precedent's `dependents`.
- Test: set `A1=B1+1`, then set `A1=5`, then edit B1. Assert A1 is NOT recalculated.

**Phase:** DAG core (Phase 3). Cannot be retrofitted cleanly.

---

### Pitfall 2: Cycle Detection Disconnected From the Evaluator Loop

**What goes wrong:** Cycle detection runs as a separate DFS returning a bool. Indirect cycles or pre-existing cycles in loaded files are missed at evaluation time. The evaluator enters an infinite loop or stack overflow.

**Prevention:**
- Use Kahn's algorithm as the canonical recalculation driver. Any cell not processed after BFS completes is part of a cycle — mark all such cells `#CIRC`. No separate cycle detection pass needed.
- On every formula mutation, re-run the topological sort for the affected subgraph before committing.

**Phase:** DAG core (Phase 3). Tightly coupled with Pitfall 1.

---

### Pitfall 3: Operator Precedence Implemented as Flat Left-to-Right

**What goes wrong:** `=2+3*4` evaluates to 20 instead of 14. Excel's right-associative `^`: `2^3^2` should be 512 (= 2^9), gets 64 (= 8^2). Unary negation: `=-2^2` should be `-4` (negation lower precedence than `^`), gets 4.

**Prevention:**
- Define the precedence table **before writing a single line of parser code**:
  1. `^` (right-associative)
  2. Unary negation/plus
  3. `*`, `/`
  4. `+`, `-`
  5. `&` (string concatenation)
  6. `=`, `<>`, `<`, `>`, `<=`, `>=`
- Implement a Pratt parser or explicit precedence climbing. Test: `2+3*4=14`, `2^3^2=512`, `-2^2=-4`.

**Phase:** Formula Parser (Phase 2). Precedence table must exist before parser is written.

---

### Pitfall 4: Cell Reference Stored as a Plain String

**What goes wrong:** `$A$1`, `$A1`, `A$1`, and `A1` are all stored as the string `"A1"`. The absolute/relative distinction is lost at parse time. Future copy-paste, relative offset math, or range operations require a data model rewrite.

**Prevention:**
- Model a cell reference as a struct with four fields: `{col, row, col_absolute, row_absolute}`. Parse all four forms into distinct structs from day one. In v1, treat all as absolute in evaluation — but preserve the struct.

**Phase:** Formula Parser (Phase 2). Must be correct at parse time.

---

### Pitfall 5: Range Nodes Expanded Eagerly at Parse Time

**What goes wrong:** `=SUM(A1:A10)` expands to `[A1, A2, ..., A10]` at parse time. Dependency tracking and evaluation use different expansion logic → results diverge for sparse ranges or cells added after formula entry.

**Prevention:**
- Ranges in the AST must remain as `RangeRef { from: CellRef, to: CellRef }`, never expanded. Both the DAG dependency scanner and the evaluator expand ranges independently using identical logic.
- Test: set A1:A5=1, compute `=SUM(A1:A10)` → expect 5. Set A7=99 → expect 104.

**Phase:** Parser + DAG integration boundary (Phase 2-3).

---

### Pitfall 6: Single-Level Dirty Propagation

**What goes wrong:** When B1 changes, only direct dependents of B1 are recalculated. If `C1=B1+1` and `D1=C1+1`, editing B1 recalculates C1 but D1 uses C1's old value — or is not recalculated at all.

**Prevention:**
- Never implement dirty propagation as single-level fan-out. Derive the full recalculation set by BFS/DFS from changed cells to their transitive dependents. Sort that set topologically, then evaluate in order.
- Test: `A1=1, B1=A1+1, C1=B1+1, D1=C1+1`. Change A1=10. Assert D1=13.

**Phase:** DAG core (Phase 3). This is the central correctness invariant.

---

## Moderate Pitfalls

---

### Pitfall 7: Error Values Coerced to Zero or Null

**What goes wrong:** A cell evaluates to `#DIV/0!`. A dependent cell receives this, but the evaluator coerces it to 0. Downstream formulas silently compute wrong values.

**Prevention:**
- Model cell values as a discriminated union: `Number | String | Bool | Error`. Arithmetic on an `Error` operand returns `Error` (propagating the original error code).

**Phase:** Evaluator (Phase 4).

---

### Pitfall 8: Parser Rejects Valid Input With Whitespace

**What goes wrong:** `=SUM( A1 , A2 )` fails even though Excel accepts spaces around commas and inside parentheses.

**Prevention:**
- Tokenizer skips all whitespace between tokens (not inside string literals). Test liberal spacing as part of parser test suite.

**Phase:** Formula Parser (Phase 2).

---

### Pitfall 9: String Literals With Embedded Commas or Quotes Break Argument Parsing

**What goes wrong:** `=IF(A1="hello, world", 1, 0)` — comma inside string treated as argument separator. `=IF(A1="say ""hi""", 1, 0)` — Excel's double-quote escape not handled.

**Prevention:**
- Complete string literal tokenization before argument splitting. Handle `""` as an escaped double-quote. Argument splitting at token level (on `COMMA` tokens), not character level.

**Phase:** Lexer/tokenizer (Phase 2 start).

---

### Pitfall 10: Cell Address vs. Function Name Ambiguity for Multi-Letter Columns

**What goes wrong:** `=AA1` parsed as function `AA` called with argument `1` instead of cell reference `AA1`.

**Prevention:**
- Lexer rule: uppercase letters followed immediately by digits (no space, no `(`) = cell reference. Uppercase letters followed by `(` = function name. Implement as lexer state rule.
- Test: `AA1`, `ZZ100`, `AAA1` as cell refs; `SUM(`, `IF(` as function names.

**Phase:** Lexer (Phase 2 start, before parser).

---

### Pitfall 11: REPL Input Classification Ambiguous

**What goes wrong:** `hello` — is it a string value, a cell reference, or an error? `1e5` treated as a string. `=sum(...)` fails because function lookup is case-sensitive.

**Prevention:**
- REPL dispatch: starts with `=` (case-insensitive) → formula; matches number pattern including scientific notation → numeric; otherwise → string.
- Function names normalized to uppercase before lookup in function registry.

**Phase:** REPL (Phase 5).

---

### Pitfall 12: Batch Mutations Trigger N Independent Topological Sorts

**What goes wrong:** Loading a saved file writes N cells. Engine runs N separate incremental recalculations, each potentially using stale state from the previous mutation.

**Prevention:**
- Design the recalculation API to accept a **set** of changed cells, not a single cell. For batch mutations: collect all changed cells, compute union of transitive dependent sets, run one topological sort over the union, recalculate in order.

**Phase:** DAG core API design (Phase 3). API shape decision, not optimization.

---

## Minor Pitfalls

---

### Pitfall 13: Off-By-One Between Internal Indices and A1 Notation

**What goes wrong:** Internally 0-indexed (`[0][0]` = A1). Display and formulas use 1-indexed. Conversion bugs appear as formulas pointing to wrong cell by exactly one row or column.

**Prevention:**
- Define one canonical coordinate system. Two conversion functions (`a1_to_index`, `index_to_a1`), used everywhere. Never inline the column-letter-to-number arithmetic.

**Phase:** Cell model (Phase 1).

---

### Pitfall 14: Persistence Saves Computed Values Instead of Formulas

**What goes wrong:** Serialization saves `42` rather than `=A1+1`. On reload, all cells are constants. The DAG has no edges. The spreadsheet is dead.

**Prevention:**
- Serialization stores the raw formula string for formula cells, raw input for literals. Computed value is always re-derived by a full recalculation pass after loading.

**Phase:** Persistence (Phase 5).

---

### Pitfall 15: Circular Reference Error Reported on Wrong Cell

**What goes wrong:** `A1=B1, B1=C1, C1=A1` — error reported on whichever cell DFS visited last, not the one the user just edited. User edits C1, gets `#CIRC` on A1.

**Prevention:**
- Report `#CIRC` on all cells in the cycle. Kahn's algorithm identifies the complete set (cells with remaining in-degree > 0 after BFS = all cycle members). Mark all of them.

**Phase:** DAG core (Phase 3), visible in REPL (Phase 5).

---

## Phase-Specific Warnings

| Phase | Likely Pitfall | Mitigation |
|-------|---------------|------------|
| Cell Model | Off-by-one (P13) | Two canonical conversion functions |
| Cell Model | API shape for batch mutations (P12) | Accept set of changed cells from day one |
| Lexer | Cell ref vs. function name (P10) | Lexer state rule |
| Lexer | String with embedded chars (P9) | Complete string tokenization first |
| Formula Parser | Operator precedence flat (P3) | Define precedence table before writing parser |
| Formula Parser | Reference as plain string (P4) | Typed struct from day one |
| Formula Parser | Range expanded at parse time (P5) | Range stays as AST node |
| Formula Parser | Whitespace rejection (P8) | Tokenizer skips all inter-token whitespace |
| DAG Core | Stale edges on overwrite (P1) | Dual-map (precedents + dependents) |
| DAG Core | Cycle detection disconnected (P2) | Kahn's as canonical evaluator loop |
| DAG Core | Single-level dirty propagation (P6) | Full transitive + topological sort |
| Evaluator | Error coercion to zero (P7) | Discriminated union value type |
| REPL | Input classification (P11) | Explicit dispatch rules |
| Persistence | Saving computed values (P14) | Serialize raw formula string; recompute on load |

---

## Sources

- ECMA-376 (Office Open XML), Section 18.17: Excel formula evaluation semantics and error propagation
- Vaughan Pratt, "Top Down Operator Precedence" (1973)
- Bob Nystrom, "Crafting Interpreters", Chapter 17: Pratt parser with precedence table
- HyperFormula (Handsontable): reference implementation with dual-map dependency tracking and Kahn-based recalculation
- Kahn, A.B., "Topological Sorting of Large Networks" (1962)
- Sestoft, Peter, "Software Engineering for Spreadsheets" (2012)
