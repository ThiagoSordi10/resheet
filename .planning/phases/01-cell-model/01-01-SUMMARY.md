---
phase: 01-cell-model
plan: "01"
subsystem: cell-model
tags: [types, dataclasses, A1-notation, DAG-foundation]
dependency_graph:
  requires: []
  provides: [CellAddress, CellValue, CellRef, FormulaVertex, ValueVertex, EmptyVertex, col_to_letter, letter_to_col, parse_a1, to_a1]
  affects: [parser, dag, evaluator, repl]
tech_stack:
  added: []
  patterns: [frozen-dataclass-for-dict-keys, tagged-union-via-dataclass-variants, mutable-dataclass-for-vertex-cache, bijective-base-26-column-conversion]
key_files:
  created:
    - resheet/cell.py
    - resheet/__init__.py
    - tests/test_cell.py
    - tests/__init__.py
    - pyproject.toml
  modified: []
decisions:
  - "CellAddress and CellRef use frozen=True for hashability (DAG dict keys)"
  - "FormulaVertex/ValueVertex/EmptyVertex are mutable dataclasses (computed cache must be writable)"
  - "Bijective base-26 (divmod(n-1, 26)) used for column conversion, not standard base-26"
  - "parse_a1 validates input with regex ^([A-Za-z]+)([0-9]+)$ — mitigates T-01-01 tampering threat"
  - "All types in resheet/cell.py; resheet/__init__.py re-exports all public names"
metrics:
  duration: "~20 minutes"
  completed_date: "2026-04-13"
  tasks_completed: 2
  tasks_total: 2
  files_created: 5
  files_modified: 0
---

# Phase 01 Plan 01: Cell Model Foundation Summary

**One-liner:** Frozen dataclass CellAddress with bijective base-26 A1 conversion, four-variant CellValue union (NumberVal/StringVal/BoolVal/CellError), frozen CellRef, and mutable FormulaVertex/ValueVertex/EmptyVertex for DAG nodes.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Project scaffold + CellAddress with A1 conversion (TDD) | fabd466 | pyproject.toml, resheet/__init__.py, resheet/cell.py, tests/__init__.py, tests/test_cell.py |
| 2 | CellValue union, CellRef, and Vertex types (TDD) | d0a3679 | resheet/cell.py, resheet/__init__.py, tests/test_cell.py |

## What Was Built

`resheet/cell.py` — single module containing all foundational types:

- **CellAddress** (`@dataclass(frozen=True)`): hashable `(col, row)` pair usable as dict key in the DAG. 0-based internally.
- **col_to_letter / letter_to_col**: bijective base-26 column conversion. Handles single-letter (A–Z), double-letter (AA–ZZ), triple-letter (AAA+). Round-trip verified for 300+ cases in research; covered by 6 test functions.
- **parse_a1 / to_a1**: A1 notation parse and format. `parse_a1` validates input with `^([A-Za-z]+)([0-9]+)$` regex — mitigates T-01-01 (untrusted user input). 0-based conversion: `parse_a1('A1')` → `CellAddress(col=0, row=0)`.
- **NumberVal, StringVal, BoolVal, CellError** (all `@dataclass(frozen=True)`): four-variant CellValue union. Structural pattern matching (`match`/`case`) works natively — `@dataclass` sets `__match_args__` automatically.
- **CellValue**: `Union[NumberVal, StringVal, BoolVal, CellError]` type alias.
- **CellRef** (`@dataclass(frozen=True)`): `(col, row, col_absolute=False, row_absolute=False)` — stores cell references inside formulas with absolute/relative flags.
- **FormulaVertex, ValueVertex, EmptyVertex** (plain `@dataclass`, mutable): DAG node types. `FormulaVertex.computed` starts as `None`, written by the evaluator after evaluation — must NOT be frozen.
- **Vertex**: `Union[FormulaVertex, ValueVertex, EmptyVertex]` type alias.

## Test Coverage

25 test functions in `tests/test_cell.py` covering CELL-01 through CELL-04:

| Requirement | Tests | Status |
|-------------|-------|--------|
| CELL-01 — CellAddress + A1 conversion | 13 | PASS |
| CELL-02 — CellValue four-variant union | 4 | PASS |
| CELL-03 — Vertex type separation | 5 | PASS |
| CELL-04 — CellRef with absolute flags | 3 | PASS |

All 25 tests pass: `python3 -m pytest tests/test_cell.py -v` exits 0.

## Decisions Made

1. **Bijective base-26 for column conversion** — `divmod(n-1, 26)` inside the loop, NOT `divmod(n, 26)`. Standard base-26 produces wrong results for Z (index 25) and all multi-letter columns. Verified with 300-case round-trip test in research phase.

2. **Vertex types are mutable** — `FormulaVertex`, `ValueVertex`, `EmptyVertex` do not use `frozen=True`. The evaluator (Phase 4) writes `FormulaVertex.computed` in-place. Freezing vertex types would cause `FrozenInstanceError` at evaluation time.

3. **No base class for CellValue variants** — Python structural pattern matching requires no shared base class. `Union` type alias is idiomatic and avoids ABC overhead.

4. **parse_a1 input validation** — regex `^([A-Za-z]+)([0-9]+)$` rejects empty strings, digit-only input, letter-only input. Directly mitigates T-01-01 from the plan's threat model.

5. **pyproject.toml minimal config** — `[project]` + `[tool.pytest.ini_options]` only. No build-system block needed since tests are run via `python3 -m pytest` from project root with package importable directly.

## Deviations from Plan

None — plan executed exactly as written.

TDD flow followed: RED (ImportError on missing module confirmed), GREEN (all tests pass after implementation). Both tasks used verified algorithms from RESEARCH.md without modification.

## Known Stubs

None — all exported types are fully implemented and usable. No placeholder values, no TODO fields.

## Threat Surface

No new threat surface beyond what the plan's threat model covers. `parse_a1` input validation (T-01-01 mitigation) is implemented as specified.

## Self-Check: PASSED

All files found:
- FOUND: resheet/cell.py
- FOUND: resheet/__init__.py
- FOUND: tests/test_cell.py
- FOUND: tests/__init__.py
- FOUND: pyproject.toml

All commits found:
- FOUND: fabd466 (Task 1)
- FOUND: d0a3679 (Task 2)

Final test run: 25 passed in 0.04s
