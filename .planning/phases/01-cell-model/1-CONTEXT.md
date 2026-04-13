# Phase 1: Cell Model - Context

**Gathered:** 2026-04-13
**Status:** Ready for planning

<domain>
## Phase Boundary

Define the fundamental data structures that every other component imports: typed cell addresses, value union types, vertex types, and cell reference structs. No parsing, no evaluation, no DAG logic — only the types and conversions they all depend on.

</domain>

<decisions>
## Implementation Decisions

### Value union (CellValue)
- **D-01:** `CellValue` is a union of four tagged `@dataclass` variants: `NumberVal`, `StringVal`, `BoolVal`, `CellError`
- **D-02:** `CellError` is included in Phase 1 (not deferred to Phase 4) so the full four-case union is established from the start — downstream code never needs to retroactively add a match arm
- **D-03:** Error codes to define now: `#DIV/0!`, `#REF!`, `#NAME?`, `#VALUE!`, `#CIRC!` — `CellError` holds the code as a string field

### Python type mechanism
- **D-04:** Use `@dataclass` for all variant types — clean structural pattern matching with `match`/`case` (Python 3.12+), explicit per-variant types, easy to extend
- **D-05:** `CellAddress` must be hashable (it will be used as dict key in the DAG) — use `@dataclass(frozen=True)`

### Column indexing
- **D-06:** 0-based: A=0, B=1, Z=25, AA=26 — all internal arithmetic uses 0-based column indices
- **D-07:** `col_to_letter(0)` → `'A'`, `letter_to_col('A')` → `0` — conversion functions are the canonical bridge to A1 notation

### Project layout
- **D-08:** Code lives in a `resheet/` Python package at the project root
- **D-09:** Phase 1 creates: `resheet/__init__.py`, `resheet/cell.py` (all Phase 1 types live here)
- **D-10:** Subsequent phases add: `resheet/parser.py`, `resheet/dag.py`, `resheet/evaluator.py`, `resheet/repl.py`

### Claude's Discretion
- Row indexing convention (0-based or 1-based for rows) — follow the column convention (0-based) for consistency
- Whether to add `__repr__` methods or rely on dataclass defaults
- Test file location (`tests/` directory or alongside source)

</decisions>

<specifics>
## Specific Ideas

- Learning objective is explicit: build from scratch to understand, not to ship fast. Implementations should be readable and self-explanatory.
- Python 3.12 structural pattern matching (`match`/`case`) is a deliberate choice — the evaluator in Phase 4 should read cleanly as a series of `case NumberVal(v):` arms, not `isinstance` chains.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements
- `.planning/REQUIREMENTS.md` §Cell Model — CELL-01 through CELL-04, exact field names and behavior specs
- `.planning/REQUIREMENTS.md` §Evaluator — EVAL-02, EVAL-03 for the full error type list (defined here in Phase 1)

### Project context
- `.planning/PROJECT.md` — Core value, constraints (build from scratch, learning focus)
- `.planning/ROADMAP.md` §Phase 1 — Goal, success criteria (round-trip test, value union inspectability, vertex type separation)

No external specs or ADRs — all requirements are captured in the files above.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- None — this is the first phase; `resheet/` package does not exist yet

### Established Patterns
- None yet — Phase 1 establishes the patterns

### Integration Points
- Phase 2 (Parser) imports `CellAddress`, `CellRef`, `CellValue` from `resheet/cell.py`
- Phase 3 (DAG) uses `CellAddress` as dict key — must be hashable (`frozen=True`)
- Phase 4 (Evaluator) pattern-matches on all four `CellValue` variants

</code_context>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 01-cell-model*
*Context gathered: 2026-04-13*
