"""
resheet/cell.py — foundational types for the resheet spreadsheet engine.

All Phase 1 types live here:
  - CellAddress: hashable cell coordinate (used as DAG dict key)
  - Column/A1 conversion utilities: col_to_letter, letter_to_col, parse_a1, to_a1
  - CellValue union: NumberVal, StringVal, BoolVal, CellError
  - CellRef: cell reference with absolute/relative flags
  - Vertex types: FormulaVertex, ValueVertex, EmptyVertex
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Union, Optional
import re


# ---------------------------------------------------------------------------
# CellAddress — hashable, used as DAG dict key
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CellAddress:
    col: int  # 0-based: A=0, Z=25, AA=26
    row: int  # 0-based: row 1 in A1 notation = row 0 internally


# ---------------------------------------------------------------------------
# Column / A1 conversion utilities
# ---------------------------------------------------------------------------

def col_to_letter(n: int) -> str:
    """Convert 0-based column index to Excel column letter(s).

    col_to_letter(0)  -> 'A'
    col_to_letter(25) -> 'Z'
    col_to_letter(26) -> 'AA'
    col_to_letter(701) -> 'ZZ'
    """
    result = ''
    n += 1  # shift to 1-based for bijective base-26
    while n > 0:
        n, rem = divmod(n - 1, 26)
        result = chr(ord('A') + rem) + result
    return result


def letter_to_col(s: str) -> int:
    """Convert Excel column letter(s) to 0-based column index.

    letter_to_col('A')  -> 0
    letter_to_col('Z')  -> 25
    letter_to_col('AA') -> 26
    letter_to_col('ZZ') -> 701
    """
    result = 0
    for ch in s.upper():
        result = result * 26 + (ord(ch) - ord('A') + 1)
    return result - 1


_A1_RE = re.compile(r'^([A-Za-z]+)([0-9]+)$')


def parse_a1(addr: str) -> CellAddress:
    """Parse A1-notation string to CellAddress (0-based col and row).

    parse_a1('A1')   -> CellAddress(col=0, row=0)
    parse_a1('B2')   -> CellAddress(col=1, row=1)
    parse_a1('AA1')  -> CellAddress(col=26, row=0)
    parse_a1('ZZ100') -> CellAddress(col=701, row=99)

    Raises ValueError for invalid input (empty string, digits only, letters only).
    """
    m = _A1_RE.match(addr)
    if not m:
        raise ValueError(f"Invalid A1 address: {addr!r}")
    col_str, row_str = m.groups()
    return CellAddress(col=letter_to_col(col_str), row=int(row_str) - 1)


def to_a1(address: CellAddress) -> str:
    """Format CellAddress to A1-notation string.

    to_a1(CellAddress(0, 0))   -> 'A1'
    to_a1(CellAddress(26, 0))  -> 'AA1'
    to_a1(CellAddress(701, 99)) -> 'ZZ100'
    """
    return col_to_letter(address.col) + str(address.row + 1)


# ---------------------------------------------------------------------------
# CellValue — typed union, four variants (all frozen/immutable)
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
    code: str  # one of: '#DIV/0!' | '#REF!' | '#NAME?' | '#VALUE!' | '#CIRC!'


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
    formula: str                          # raw formula string, e.g. '=SUM(A1:B3)'
    computed: Optional[CellValue] = None  # filled by evaluator after evaluation


@dataclass
class ValueVertex:
    address: CellAddress
    value: CellValue                      # set directly by user input


@dataclass
class EmptyVertex:
    address: CellAddress


Vertex = Union[FormulaVertex, ValueVertex, EmptyVertex]
