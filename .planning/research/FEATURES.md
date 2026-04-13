# Feature Landscape

**Domain:** Spreadsheet calculation engine with terminal REPL
**Researched:** 2026-04-13
**Confidence:** HIGH (spreadsheet engine design is a mature, well-documented domain)

---

## Table Stakes

Features without which this is not a spreadsheet engine.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Cell model (address → value) | Fundamental unit | Low | Grid of named cells; scalars: number, string, bool |
| Formula input with `=` prefix | Universal convention | Low | `=SUM(A1:B3)` vs raw value `42` |
| Expression evaluation (arithmetic, comparison, logical) | Formulas compute | Medium | `+`, `-`, `*`, `/`, `^`, `=`, `<>`, `<`, `>`, `<=`, `>=`, `&` |
| Direct cell references (A1) | Inter-cell computation | Medium | Core of the formula system |
| Range references (A1:B3) | Multi-cell aggregations | Medium | Rectangular ranges; iteration over cells |
| Absolute references ($A$1, A$1, $A1) | Copy-paste semantics | Medium | Row lock, column lock, fully absolute |
| Dependency graph (DAG) | Correct and minimal recalculation | High | The stated core value; without it, full-sheet recalc on every change |
| Topological sort recalculation | Cells evaluate in dependency order | High | Kahn's or DFS-based topo sort on DAG |
| Circular reference detection | Prevent infinite loops | Medium | Detect cycle in DAG; report `#CIRC!` |
| Error types: `#DIV/0!`, `#REF!`, `#NAME?`, `#VALUE!`, `#CIRC!` | Excel-compatible error model | Medium | Errors propagate through formula chains |
| Error propagation | `#VALUE!` in A1 → `#VALUE!` in `=A1+1` | Low (once errors exist) | Depends on error type model being present |
| Core functions: SUM, IF, AVERAGE, MIN, MAX, COUNT | Every spreadsheet user expects these | Medium | ~6 functions cover ~80% of real use |
| REPL: set cell value | Primary interaction | Low | `A1 = 42` or `B2 = =SUM(A1:A5)` |
| REPL: display cell value | See evaluated result | Low | `A1` → prints `42` |
| REPL: display cell formula | See formula behind value | Low | `?A1` → prints `=SUM(A1:A5)` |
| REPL: print grid view | Navigate sheet state | Low | ASCII table of current cells |

---

## Differentiators

Features that make this project interesting as a learning artifact.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Dependency graph visualization | Educational: see the DAG in terminal | Low-Med | ASCII or DOT format; shows what depends on what |
| Recalculation trace/debug mode | Educational: see which cells recalculated in what order | Low | Log topo-sort output during recalc; the learning payoff |
| REPL: watch mode | Auto-print affected cells after each change | Low | Shows DAG in action live |
| Persistence: save/load as JSON | Session persistence; iterative exploration | Medium | JSON preserves formulas, not just values |
| Named ranges / variables | `revenue = A1:A12`; readable formulas | Medium | Requires symbol table alongside cell table |
| String functions: LEN, LEFT, RIGHT, UPPER, LOWER, TRIM | More expressive formulas | Low-Med | Incrementally addable once core is solid |
| Logical functions: AND, OR, NOT, IFERROR | Common patterns; IFERROR reduces noise | Low | Useful quality-of-life additions |
| Sheet-level stats command | Count cells, formula cells, error cells | Low | Good engine state introspection |
| VLOOKUP / INDEX+MATCH | Real-world formulas; tests range-lookup complexity | High | Meaningful algorithmic work; good Phase 3 candidate |

---

## Anti-Features

Things to deliberately NOT build in v1.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Web / GUI interface | Stated out of scope; adds framework complexity that obscures engine learning | REPL terminal is sufficient |
| Full Excel `.xlsx` import/export | Import complexity overwhelms engine work | Use JSON persistence |
| Volatile functions (NOW, RAND, OFFSET) | Require special recalc treatment (always-dirty); complicates DAG correctness | Skip in v1; document as known gap |
| Cell formatting / styles | Pure presentation, zero engine value | Print raw evaluated values |
| Full function library (400+ Excel functions) | Diminishing returns | Implement ~15 core functions; stub rest as `#NAME?` |
| Array formulas / spill | Very complex; requires engine mastery first | Out of scope for v1 |
| Pivot tables | Aggregation views; separate from calculation engine | Skip |
| Collaborative / multi-user editing | CRDT complexity; orthogonal to engine learning | Skip |
| Multiple sheets (Sheet2!A1) | Significant namespace/DAG complexity | Future phase |

---

## Feature Dependencies

```
Cell model (address → value)
  └─► Formula input with = prefix
        └─► Expression evaluator (arithmetic, comparison)
              └─► Direct cell references (A1)
                    ├─► Range references (A1:B3)
                    │     └─► Core function library (SUM, AVERAGE, MIN, MAX, COUNT, IF)
                    └─► Dependency graph (DAG)
                          ├─► Circular reference detection
                          ├─► Topological sort recalculation
                          └─► Error propagation

Error type model (#VALUE!, #REF!, #NAME?, #DIV/0!, #CIRC!)
  └─► Error propagation through formula chains

REPL: set / get cell
  └─► REPL: grid view
        └─► REPL: watch mode (differentiator)

Persistence (save/load JSON)
  └─► Requires: full cell model + formula storage (not just evaluated values)
```

---

## MVP Recommendation

**Phase 1 — Engine core:**
1. Cell model — scalar values (number, string, bool)
2. Formula parser — `=` prefix, arithmetic operators, cell references (A1, $A$1, A1:B3)
3. Expression evaluator — arithmetic, comparison, `&` concatenation
4. Dependency graph (DAG) — rebuild on every cell write
5. Circular reference detection — fail-fast with clear error
6. Topological sort recalculation — correct order, minimal recompute
7. Error types — `#DIV/0!`, `#REF!`, `#NAME?`, `#VALUE!`, `#CIRC!`
8. Core functions — SUM, IF, AVERAGE, MIN, MAX, COUNT

**Phase 2 — REPL UX:**
1. Set cell, get cell, view formula
2. ASCII grid view
3. Recalculation trace/debug mode — strongly recommended; this is the learning payoff
4. Persistence: save/load as JSON

**Defer to later phases:**
- Named ranges, string/logical functions, date/time, multi-sheet references
- Volatile functions (NOW, RAND) — known DAG edge case; document as future work

---

## Sources

- ECMA-376 Open XML standard
- HyperFormula architecture (Handsontable)
- DAG-based recalculation is a well-documented CS pattern
