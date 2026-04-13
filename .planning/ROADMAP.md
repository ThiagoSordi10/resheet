# Roadmap: resheet

## Overview

resheet is built bottom-up, matching its strict dependency hierarchy: the cell model must exist before the parser, the parser before the DAG, the DAG before the evaluator, and the evaluator before the REPL. Each phase delivers a fully tested, independently verifiable layer of the engine. The result is a terminal spreadsheet engine where the DAG is the product — correct topological recalculation, cycle detection, and no stale edges.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: Cell Model** - Typed cell addresses, value union, and vertex types — the foundation everything else imports
- [ ] **Phase 2: Formula Parser** - Lexer and recursive-descent parser producing AST + dependency list
- [ ] **Phase 3: Dependency Graph** - DAG with dual-map adjacency, Kahn topo sort, and cycle detection
- [ ] **Phase 4: Evaluator and Functions** - AST walker, error propagation, and core function registry
- [ ] **Phase 5: REPL, Debug, and Persistence** - Terminal interface, debug trace mode, and JSON save/load

## Phase Details

### Phase 1: Cell Model
**Goal**: The fundamental data structures that every other component depends on exist, are typed correctly, and pass tests in isolation
**Depends on**: Nothing (first phase)
**Requirements**: CELL-01, CELL-02, CELL-03, CELL-04
**Success Criteria** (what must be TRUE):
  1. A cell address can be created from A1 notation and round-tripped back to A1 without loss (including columns beyond Z such as AA1)
  2. A CellValue holds exactly one of: Number, String, Bool, or Error — and the type is inspectable without casting
  3. The engine distinguishes FormulaVertex, ValueVertex, and EmptyVertex as separate types
  4. A cell reference struct carries col, row, col_absolute, row_absolute fields — never a plain string
**Plans:** 1 plan
Plans:
- [ ] 01-01-PLAN.md — TDD: CellAddress, CellValue union, CellRef, Vertex types, A1 conversion functions

### Phase 2: Formula Parser
**Goal**: A purely functional parser converts formula strings into a typed AST and a flat dependency list, with correct operator precedence and no runtime side effects
**Depends on**: Phase 1
**Requirements**: PARS-01, PARS-02, PARS-03, PARS-04, PARS-05, PARS-06
**Success Criteria** (what must be TRUE):
  1. Input starting with `=` is parsed as a formula; all other input is treated as a literal value
  2. Tokenizer correctly disambiguates `AA1` (cell reference) from `AA(` (function call) and handles $A$1, A$1, $A1 absolute/relative variants
  3. `=2+3*4` evaluates to 14 and `=2^3^2` evaluates to 512 — operator precedence and right-associativity are correct
  4. Parsing `=SUM(A1:B3)+C1` produces both an AST and a dependency list containing A1:B3 (as a RangeRef node, unexpanded) and C1
  5. The parser accepts arbitrary whitespace between tokens without error
**Plans**: TBD

### Phase 3: Dependency Graph
**Goal**: The DAG tracks cell dependencies with a dual-map structure, recalculates in correct topological order, and identifies all cycle members in a single Kahn BFS pass
**Depends on**: Phase 2
**Requirements**: DAG-01, DAG-02, DAG-03, DAG-04, DAG-05, DAG-06
**Success Criteria** (what must be TRUE):
  1. Setting A1=B1+1 then overwriting A1=5 and then editing B1 does NOT trigger recalculation of A1 (no stale edges)
  2. A chain A1=1, B1=A1+1, C1=B1+1, D1=C1+1 — changing A1=10 results in D1=13 (transitive dirty propagation works)
  3. A circular reference between two or more cells causes every cell in the cycle to be marked #CIRC!, not just the last visited
  4. A batch of N changed cells triggers exactly one topological sort pass, not N independent passes
**Plans**: TBD

### Phase 4: Evaluator and Functions
**Goal**: The evaluator walks topologically sorted vertices, dispatches on AST node type, propagates errors through the type union, and supports the core function set
**Depends on**: Phase 3
**Requirements**: EVAL-01, EVAL-02, EVAL-03, EVAL-04, FUNC-01, FUNC-02, FUNC-03, FUNC-04, FUNC-05, FUNC-06, FUNC-07, FUNC-08
**Success Criteria** (what must be TRUE):
  1. `=1/0` produces `#DIV/0!` and a formula referencing that cell also produces an error (not 0 or null)
  2. `=SUM(A1:A5)` correctly sums the range; `=IF(A1>0, "pos", "neg")` returns the correct branch; `=AVERAGE`, `=MIN`, `=MAX`, `=COUNT` produce correct results
  3. Logical functions AND, OR, NOT and utility functions IFERROR, LEN, LEFT, RIGHT, UPPER, LOWER, TRIM all evaluate correctly
  4. Editing a single cell recalculates only the affected subgraph — unrelated cells are not re-evaluated
**Plans**: TBD

### Phase 5: REPL, Debug, and Persistence
**Goal**: The engine is accessible from the terminal — users can set and inspect cells, view the grid, trace evaluation order, and save/load spreadsheet state
**Depends on**: Phase 4
**Requirements**: REPL-01, REPL-02, REPL-03, REPL-04, REPL-05, REPL-06, DBG-01, PERS-01, PERS-02
**Success Criteria** (what must be TRUE):
  1. User can type `A1 = =SUM(B1:B3)` to set a formula and `A1` to read its computed value in the REPL
  2. User can type `?A1` to see the stored formula string, and `grid` to see an ASCII table of all populated cells
  3. After each change, REPL automatically prints the cells that were recalculated and their new values (watch mode)
  4. Debug/trace mode prints the topological evaluation order — which cells were recalculated and in what sequence
  5. User can `save sheet.json` and `load sheet.json`; after loading, all formula cells show correct computed values (full recalc on load, formulas stored not values)
**UI hint**: yes
**Plans**: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Cell Model | 0/1 | Planning complete | - |
| 2. Formula Parser | 0/? | Not started | - |
| 3. Dependency Graph | 0/? | Not started | - |
| 4. Evaluator and Functions | 0/? | Not started | - |
| 5. REPL, Debug, and Persistence | 0/? | Not started | - |
