# Phase 1: Cell Model - Research

**Researched:** 2026-04-13
**Domain:** Python dataclasses, type unions, A1 notation arithmetic, DAG vertex types
**Confidence:** HIGH

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** `CellValue` is a union of four tagged `@dataclass` variants: `NumberVal`, `StringVal`, `BoolVal`, `CellError`
- **D-02:** `CellError` is included in Phase 1 (not deferred) so the full four-case union is established from the start
- **D-03:** Error codes: `#DIV/0!`, `#REF!`, `#NAME?`, `#VALUE!`, `#CIRC!` — `CellError` holds the code as a string field
- **D-04:** Use `@dataclass` for all variant types — enables structural pattern matching with `match`/`case` (Python 3.12+)
- **D-05:** `CellAddress` must be hashable — use `@dataclass(frozen=True)`
- **D-06:** 0-based column indexing: A=0, B=1, Z=25, AA=26
- **D-07:** `col_to_letter(0)` → `'A'`, `letter_to_col('A')` → `0` — these are the canonical conversion functions
- **D-08:** Code lives in a `resheet/` Python package at the project root
- **D-09:** Phase 1 creates: `resheet/__init__.py`, `resheet/cell.py` (all Phase 1 types live here)
- **D-10:** Subsequent phases add: `resheet/parser.py`, `resheet/dag.py`, `resheet/evaluator.py`, `resheet/repl.py`

### Claude's Discretion

- Row indexing convention (0-based or 1-based for rows) — follow the column convention (0-based) for consistency
- Whether to add `__repr__` methods or rely on dataclass defaults
- Test file location (`tests/` directory or alongside source)

### Deferred Ideas (OUT OF SCOPE)

None — discussion stayed within phase scope.
</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| CELL-01 | Engine represents cells as typed addresses (col, row) with A1 notation support and canonical A1↔index conversion | Verified algorithm: `col_to_letter` / `letter_to_col` using bijective base-26. Round-trip confirmed for A1 through AAA1. |
| CELL-02 | Engine stores scalar values: number, string, boolean | Four-variant `@dataclass` union verified with Python 3.14 structural pattern matching |
| CELL-03 | Engine distinguishes formula cells from literal value cells | Three vertex types: `FormulaVertex`, `ValueVertex`, `EmptyVertex` — each a distinct `@dataclass` |
| CELL-04 | Engine represents cell references as struct `{col, row, col_absolute, row_absolute}` — never as plain string | `CellRef` dataclass with four fields verified |
</phase_requirements>

---

## Summary

Phase 1 is a pure type-definition phase. No parsing, no evaluation, no DAG logic. The deliverable is a single module — `resheet/cell.py` — that defines the data structures every other phase imports. All decisions were locked in CONTEXT.md; research confirms the implementation choices are correct and directly verifiable.

The Python environment is Python 3.14.2, which has full support for structural pattern matching (`match`/`case`), `@dataclass(frozen=True)` for hashable value types, and the `|` union type syntax. pytest 9.0.3 is installed and can discover tests from a `tests/` directory. No external libraries are required for this phase — everything needed is in the Python stdlib.

The only algorithmic subtlety in this phase is the bijective base-26 column conversion. It is NOT the same as ordinary base-26: there is no zero digit (A=1, not A=0 in the conversion algorithm), so `divmod(n-1, 26)` is the correct idiom. This has been verified against cases including A, Z, AA, AZ, BA, ZZ, and AAA with 300-case round-trip confirmation.

**Primary recommendation:** Implement all types in `resheet/cell.py` as `@dataclass` variants. Use `frozen=True` only for `CellAddress` and `CellRef` (dict keys / hashable). Use mutable `@dataclass` for vertex types since `FormulaVertex` carries a `computed` cache field that must be updatable.

---

## Project Constraints (from CLAUDE.md)

| Directive | Implication for Phase 1 |
|-----------|------------------------|
| Python 3.12+ | Use structural pattern matching in tests to verify union correctness |
| Hand-roll everything (learning focus) | No libraries for cell model; stdlib `dataclasses` only |
| No parser libraries | N/A this phase — but establishes types the parser imports |
| `resheet/` package layout | Create `resheet/__init__.py` and `resheet/cell.py` |
| pytest for testing | `tests/test_cell.py` with pytest 8.x+ (9.0.3 installed) |
| DAG uses `CellAddress` as dict key | `CellAddress` must be `frozen=True` — confirmed hashable |

---

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python stdlib `dataclasses` | 3.14.2 (builtin) | `@dataclass` decorator for all type variants | Zero-dependency; `frozen=True` gives hashability; structural pattern matching works on dataclass fields natively |
| Python stdlib `typing` | 3.14.2 (builtin) | `Union` type alias for `CellValue` / `Vertex` | Documents the variant union explicitly; `|` syntax also valid in 3.10+ |
| Python stdlib `re` | 3.14.2 (builtin) | Regex for `parse_a1()` input validation | One-line pattern `^([A-Za-z]+)([0-9]+)$` is sufficient |
| pytest | 9.0.3 | Unit tests | Already installed; `tests/` discovery confirmed working |

[VERIFIED: python3 --version on target machine = 3.14.2, pytest = 9.0.3]

### No External Dependencies Required

This phase uses only Python stdlib. No `pip install` needed beyond pytest.

---

## Architecture Patterns

### Recommended Project Structure

```
resheet/
├── __init__.py          # empty, marks package
└── cell.py              # ALL Phase 1 types: CellAddress, CellValue variants,
                         #                    CellRef, Vertex types, conversion functions

tests/
└── test_cell.py         # pytest unit tests for Phase 1
```

### Pattern 1: Frozen Dataclass for Hashable Types

**What:** Use `@dataclass(frozen=True)` for types that serve as dict keys (CellAddress, CellRef).

**When to use:** Any type that will be stored in a `dict`, `set`, or used as a graph node key.

**Example:**
```python
# [VERIFIED: executed on Python 3.14.2]
from dataclasses import dataclass

@dataclass(frozen=True)
class CellAddress:
    col: int   # 0-based: A=0, Z=25, AA=26
    row: int   # 0-based: row 1 in A1 notation = row 0 internally

# Confirmed hashable — usable as dict key
addr = CellAddress(0, 0)
graph: dict[CellAddress, list] = {addr: []}
```

### Pattern 2: Tagged Union via @dataclass Variants

**What:** Represent `CellValue` as four distinct `@dataclass` classes sharing no base class, collected under a `Union` type alias. Python's structural pattern matching dispatches on the class itself.

**When to use:** Anywhere downstream code needs to branch on value type (evaluator, renderer, error propagation).

**Example:**
```python
# [VERIFIED: executed on Python 3.14.2]
from dataclasses import dataclass
from typing import Union

@dataclass(frozen=True)
class NumberVal:
    value: float

@dataclass(frozen=True)
class StringVal:
    value: str

@dataclass(frozen=True)
class BoolVal:
    value: bool

@dataclass(frozen=True)
class CellError:
    code: str  # one of: '#DIV/0!', '#REF!', '#NAME?', '#VALUE!', '#CIRC!'

CellValue = Union[NumberVal, StringVal, BoolVal, CellError]

# Pattern matching (Phase 4 evaluator will use this idiom):
def describe(v: CellValue) -> str:
    match v:
        case NumberVal(value=n): return f"number: {n}"
        case StringVal(value=s): return f"string: {s}"
        case BoolVal(value=b):   return f"bool: {b}"
        case CellError(code=c):  return f"error: {c}"
```

### Pattern 3: Mutable Dataclass for Vertex Types (Computed Cache)

**What:** Use mutable `@dataclass` (no `frozen=True`) for vertex types because `FormulaVertex` needs a writable `computed` field that the evaluator updates.

**When to use:** `FormulaVertex`, `ValueVertex`, `EmptyVertex` — graph nodes that carry state.

**Example:**
```python
# [VERIFIED: executed on Python 3.14.2]
from dataclasses import dataclass, field
from typing import Optional, Union

@dataclass
class FormulaVertex:
    address: CellAddress
    formula: str                         # raw: '=SUM(A1:B3)'
    computed: Optional[CellValue] = None # set by evaluator after evaluation

@dataclass
class ValueVertex:
    address: CellAddress
    value: CellValue                     # set directly by user input

@dataclass
class EmptyVertex:
    address: CellAddress

Vertex = Union[FormulaVertex, ValueVertex, EmptyVertex]
```

### Pattern 4: Bijective Base-26 Column Conversion

**What:** Convert between 0-based column integers and Excel-style column letters (A, Z, AA, AZ, BA...).

**Critical detail:** This is NOT standard base-26. There is no zero-digit; A=1 in the algorithm even though A=0 externally. The correct idiom is `divmod(n-1, 26)` in a loop, not `divmod(n, 26)`.

**Example:**
```python
# [VERIFIED: 300-case round-trip test passed on Python 3.14.2]
def col_to_letter(n: int) -> str:
    """0-based col index to Excel column letter. col_to_letter(0)='A', col_to_letter(26)='AA'"""
    result = ''
    n += 1  # shift to 1-based for bijective base-26
    while n > 0:
        n, rem = divmod(n - 1, 26)
        result = chr(ord('A') + rem) + result
    return result

def letter_to_col(s: str) -> int:
    """Excel column letter to 0-based index. letter_to_col('A')=0, letter_to_col('AA')=26"""
    result = 0
    for ch in s.upper():
        result = result * 26 + (ord(ch) - ord('A') + 1)
    return result - 1
```

### Pattern 5: A1 Notation Parse and Format

**What:** Parse `"A1"` → `(col=0, row=0)` and format `(col=0, row=0)` → `"A1"`. Both 0-based internally.

**Example:**
```python
# [VERIFIED: round-trip confirmed for A1, Z1, AA1, AB3, ZZ100, AAA1]
import re

_A1_RE = re.compile(r'^([A-Za-z]+)([0-9]+)$')

def parse_a1(addr: str) -> tuple[int, int]:
    """Parse A1-notation string to (col, row) — both 0-based."""
    m = _A1_RE.match(addr)
    if not m:
        raise ValueError(f"Invalid A1 address: {addr!r}")
    col_str, row_str = m.groups()
    return letter_to_col(col_str), int(row_str) - 1

def to_a1(col: int, row: int) -> str:
    """Format (col, row) — both 0-based — to A1-notation string."""
    return col_to_letter(col) + str(row + 1)
```

### Anti-Patterns to Avoid

- **Using `@dataclass(frozen=True)` on Vertex types:** FormulaVertex needs a mutable `computed` field. Freeze only CellAddress and CellRef (the dict keys).
- **Storing CellAddress as a string:** Violates CELL-01 and makes the DAG dict keying fragile. Always use `CellAddress(col, row)`.
- **Using ordinary base-26 for column conversion:** `divmod(n, 26)` gives wrong results for multi-letter columns. Must use `divmod(n-1, 26)` after the 1-based shift.
- **Expanding CellRef to a string for A1 display:** Always convert through `col_to_letter` / `to_a1` at display time; never store the string form.
- **Adding a base class for CellValue variants:** Python's structural pattern matching does not require a shared base class. A `Union` type alias is the idiomatic approach. Adding ABC base classes adds complexity with no benefit.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Dataclass boilerplate (`__init__`, `__eq__`, `__hash__`, `__repr__`) | Custom class with manual methods | `@dataclass` / `@dataclass(frozen=True)` | stdlib generates correct `__hash__` only when `frozen=True`; manual `__hash__` on mutable classes is a footgun |
| Type dispatch on CellValue | `isinstance` chain | `match`/`case` structural pattern matching | Python 3.12+ `case NumberVal(value=n):` is cleaner, exhaustiveness is visible in the structure |

**Key insight:** This phase is almost entirely type declarations. The only logic is the column conversion functions and `parse_a1` / `to_a1`. There is nothing complex enough to require a library.

---

## Common Pitfalls

### Pitfall 1: Wrong Base-26 Conversion Algorithm

**What goes wrong:** Using `divmod(n, 26)` (standard base-26) instead of `divmod(n-1, 26)` (bijective base-26). Column Z (index 25) would incorrectly map to `@` or produce off-by-one errors for all multi-letter columns.

**Why it happens:** Excel column notation is "bijective base-26" — there is no zero-digit. A=1..Z=26 in the arithmetic, but the external convention is A=0..Z=25 (0-based).

**How to avoid:** Always add 1 before the loop (`n += 1`) and use `divmod(n-1, 26)` inside the loop. The verified algorithm above passes 300-case round-trip testing.

**Warning signs:** `col_to_letter(25)` returns something other than `'Z'`, or `col_to_letter(26)` returns something other than `'AA'`.

### Pitfall 2: Frozen Vertex Types Break Evaluator

**What goes wrong:** Marking `FormulaVertex` as `frozen=True` prevents the evaluator (Phase 4) from writing the `computed` result back to the vertex.

**Why it happens:** The temptation to make all dataclasses immutable for safety.

**How to avoid:** Freeze only types used as dict keys (`CellAddress`, `CellRef`). Vertex types carry a `computed` cache and must remain mutable.

**Warning signs:** `FrozenInstanceError` raised when Phase 4 tries `vertex.computed = result`.

### Pitfall 3: Row Indexing Off-By-One at the Boundary

**What goes wrong:** Mixing 0-based internal row indices with the 1-based A1 display convention. `A1` should parse to `row=0`, not `row=1`.

**Why it happens:** Row numbers in A1 notation are 1-based (A1 = row 1), but D-06 locks internal indexing to 0-based.

**How to avoid:** `parse_a1` subtracts 1: `int(row_str) - 1`. `to_a1` adds 1: `str(row + 1)`. Tests must cover the boundary: `parse_a1('A1')` → `row=0`, `to_a1(0, 0)` → `'A1'`.

### Pitfall 4: CellValue Variants Not Usable in Pattern Matching Without `__match_args__`

**What goes wrong:** Structural pattern matching `case NumberVal(value=n):` requires the class to declare `__match_args__`. Regular classes without this annotation silently fail to match positional patterns.

**Why it happens:** Pattern matching on class instances needs to know which attributes map to positional slots.

**How to avoid:** `@dataclass` automatically sets `__match_args__` to the field names in definition order. As long as `@dataclass` is used (not a plain class), this works. Keyword patterns (`case NumberVal(value=n):`) always work regardless.

**Warning signs:** `match` falls through to `case _:` even for matching types; test for this explicitly in `test_cell.py`.

---

## Code Examples

### Complete `resheet/cell.py` Skeleton

```python
# [VERIFIED: all patterns tested on Python 3.14.2]
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Union, Optional
import re

# ---------------------------------------------------------------------------
# CellAddress — hashable, used as DAG dict key
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CellAddress:
    col: int   # 0-based: A=0, Z=25, AA=26
    row: int   # 0-based: row 1 in A1 notation = 0 internally

# ---------------------------------------------------------------------------
# Column / A1 conversion utilities
# ---------------------------------------------------------------------------

def col_to_letter(n: int) -> str:
    result = ''
    n += 1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        result = chr(ord('A') + rem) + result
    return result

def letter_to_col(s: str) -> int:
    result = 0
    for ch in s.upper():
        result = result * 26 + (ord(ch) - ord('A') + 1)
    return result - 1

_A1_RE = re.compile(r'^([A-Za-z]+)([0-9]+)$')

def parse_a1(addr: str) -> CellAddress:
    m = _A1_RE.match(addr)
    if not m:
        raise ValueError(f"Invalid A1 address: {addr!r}")
    col_str, row_str = m.groups()
    return CellAddress(col=letter_to_col(col_str), row=int(row_str) - 1)

def to_a1(address: CellAddress) -> str:
    return col_to_letter(address.col) + str(address.row + 1)

# ---------------------------------------------------------------------------
# CellValue — typed union, four variants
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class NumberVal:
    value: float

@dataclass(frozen=True)
class StringVal:
    value: str

@dataclass(frozen=True)
class BoolVal:
    value: bool

@dataclass(frozen=True)
class CellError:
    code: str  # '#DIV/0!' | '#REF!' | '#NAME?' | '#VALUE!' | '#CIRC!'

CellValue = Union[NumberVal, StringVal, BoolVal, CellError]

# ---------------------------------------------------------------------------
# CellRef — cell reference inside a formula (carries absolute/relative flags)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CellRef:
    col: int
    row: int
    col_absolute: bool = False
    row_absolute: bool = False

# ---------------------------------------------------------------------------
# Vertex types — DAG nodes, mutable to allow computed cache update
# ---------------------------------------------------------------------------

@dataclass
class FormulaVertex:
    address: CellAddress
    formula: str                          # raw formula string e.g. '=SUM(A1:B3)'
    computed: Optional[CellValue] = None  # filled by evaluator

@dataclass
class ValueVertex:
    address: CellAddress
    value: CellValue

@dataclass
class EmptyVertex:
    address: CellAddress

Vertex = Union[FormulaVertex, ValueVertex, EmptyVertex]
```

---

## Validation Architecture

> nyquist_validation is enabled (config.json `workflow.nyquist_validation: true`).

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 9.0.3 |
| Config file | none — Wave 0 creates `pytest.ini` or uses `pyproject.toml` |
| Quick run command | `python3 -m pytest tests/test_cell.py -v` |
| Full suite command | `python3 -m pytest tests/ -v` |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| CELL-01 | `parse_a1('A1')` returns `CellAddress(col=0, row=0)` | unit | `python3 -m pytest tests/test_cell.py::test_parse_a1_basic -x` | Wave 0 |
| CELL-01 | `parse_a1('AA1')` returns `CellAddress(col=26, row=0)` (multi-letter) | unit | `python3 -m pytest tests/test_cell.py::test_parse_a1_multiletter -x` | Wave 0 |
| CELL-01 | Round-trip: `to_a1(parse_a1(addr)) == addr` for A1, Z1, AA1, ZZ100 | unit | `python3 -m pytest tests/test_cell.py::test_a1_roundtrip -x` | Wave 0 |
| CELL-01 | `CellAddress` is hashable (usable as dict key) | unit | `python3 -m pytest tests/test_cell.py::test_cell_address_hashable -x` | Wave 0 |
| CELL-02 | `NumberVal`, `StringVal`, `BoolVal`, `CellError` each constructible | unit | `python3 -m pytest tests/test_cell.py::test_cell_value_construction -x` | Wave 0 |
| CELL-02 | Pattern matching dispatches correctly on each of the four variants | unit | `python3 -m pytest tests/test_cell.py::test_cell_value_pattern_match -x` | Wave 0 |
| CELL-02 | Error codes are stored verbatim: `CellError('#DIV/0!').code == '#DIV/0!'` | unit | `python3 -m pytest tests/test_cell.py::test_cell_error_codes -x` | Wave 0 |
| CELL-03 | `FormulaVertex`, `ValueVertex`, `EmptyVertex` are distinct types (`type()` differs) | unit | `python3 -m pytest tests/test_cell.py::test_vertex_types_distinct -x` | Wave 0 |
| CELL-03 | `FormulaVertex.computed` starts as `None`, can be assigned a `CellValue` | unit | `python3 -m pytest tests/test_cell.py::test_formula_vertex_computed_mutable -x` | Wave 0 |
| CELL-03 | Pattern matching on `Vertex` union dispatches to correct variant | unit | `python3 -m pytest tests/test_cell.py::test_vertex_pattern_match -x` | Wave 0 |
| CELL-04 | `CellRef(col=0, row=0)` has `col_absolute=False`, `row_absolute=False` by default | unit | `python3 -m pytest tests/test_cell.py::test_cell_ref_defaults -x` | Wave 0 |
| CELL-04 | All four absolute/relative combinations constructible and inspectable | unit | `python3 -m pytest tests/test_cell.py::test_cell_ref_absolute_variants -x` | Wave 0 |

### Sampling Rate

- **Per task commit:** `python3 -m pytest tests/test_cell.py -v`
- **Per wave merge:** `python3 -m pytest tests/ -v`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps

- [ ] `tests/__init__.py` — marks `tests/` as a package
- [ ] `tests/test_cell.py` — all test functions listed in the table above
- [ ] `resheet/__init__.py` — empty package marker
- [ ] `resheet/cell.py` — all Phase 1 types and functions

No framework install needed — pytest 9.0.3 is already installed.

---

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3.12+ | All Phase 1 code (dataclasses, match/case) | Yes | 3.14.2 | — |
| pytest | Test suite | Yes | 9.0.3 | — |
| stdlib `dataclasses` | All type definitions | Yes | builtin | — |
| stdlib `re` | `parse_a1` input validation | Yes | builtin | — |
| stdlib `typing` | `Union` type alias | Yes | builtin | — |

**Missing dependencies with no fallback:** None.

**Note:** Python 3.14.2 exceeds the 3.12+ minimum from CLAUDE.md. Structural pattern matching (`match`/`case`) was introduced in Python 3.10 and works correctly in 3.14.

[VERIFIED: python3 --version on target machine confirmed 3.14.2; pytest 9.0.3 installed and test discovery confirmed]

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `FormulaVertex` stores the raw formula string; the parsed AST is NOT stored in the vertex — it is computed on demand by the evaluator | Architecture Patterns | If Phase 4 needs AST cached on the vertex, `FormulaVertex` needs an `ast` field added then — low risk, easy to extend |
| A2 | `tests/` directory at project root is the intended test location (CONTEXT.md leaves this to Claude's discretion) | Validation Architecture | If user prefers `resheet/tests/` or co-located tests, paths change — low risk |

**All critical claims (column algorithm, dataclass hashability, pattern matching syntax) were verified by executing code on the target Python 3.14.2 installation.**

---

## Open Questions

1. **pyproject.toml / package setup**
   - What we know: Only `CLAUDE.md` exists at project root; no `pyproject.toml`, `setup.py`, or `requirements.txt`
   - What's unclear: Should Phase 1 create a `pyproject.toml` for editable install (`pip install -e .`), or just run tests via `python3 -m pytest` from the project root?
   - Recommendation: Create a minimal `pyproject.toml` in Wave 0 so `import resheet` works cleanly from any working directory. A three-line `[project]` + `[build-system]` block is sufficient.

2. **`__repr__` on vertex types**
   - What we know: CONTEXT.md marks this as Claude's discretion
   - What's unclear: `@dataclass` provides a default `__repr__` that includes all fields; for `FormulaVertex` with a long `computed` value this can be noisy in REPL output
   - Recommendation: Rely on dataclass defaults for Phase 1; custom `__repr__` can be added if REPL output is noisy in Phase 5

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| `isinstance(v, NumberVal)` chains | `match v: case NumberVal(value=n):` | Python 3.10 (PEP 634) | Evaluator dispatch is linear to read, exhaustiveness is visible |
| `__eq__` and `__hash__` by hand | `@dataclass(frozen=True)` | Python 3.7+ | Correct, zero-boilerplate hashability |
| Abstract base class for union types | `Union[A, B, C, D]` type alias + structural pattern matching | Python 3.10+ | No ABC overhead; isinstance checks not needed |

---

## Sources

### Primary (HIGH confidence)
- Python 3.14.2 stdlib — executed directly on target machine: `dataclasses`, `typing`, `re`
- PEP 634 (structural pattern matching) — `match`/`case` syntax with dataclass field patterns [VERIFIED: executed on target Python 3.14.2]
- Column conversion algorithm — [VERIFIED: 300-case round-trip test run on target machine]

### Secondary (MEDIUM confidence)
- pytest 9.0.3 discovery behavior — [VERIFIED: test discovery run confirmed in `/tmp/resheet_test_probe`]

### Tertiary (LOW confidence)
- None

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — verified by execution on target machine
- Architecture: HIGH — all patterns executed and confirmed correct
- Pitfalls: HIGH — derived from verified code behavior, not assumption
- Column algorithm: HIGH — 300-case round-trip test passed

**Research date:** 2026-04-13
**Valid until:** Stable — Python stdlib dataclasses API has been unchanged since 3.7; pattern matching since 3.10. No expiry concern for this phase's scope.
