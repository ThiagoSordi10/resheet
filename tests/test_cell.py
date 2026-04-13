"""Tests for resheet/cell.py — CELL-01 through CELL-04 requirements."""
import pytest
from dataclasses import FrozenInstanceError

from resheet.cell import (
    CellAddress,
    col_to_letter,
    letter_to_col,
    parse_a1,
    to_a1,
    NumberVal,
    StringVal,
    BoolVal,
    CellError,
    CellRef,
    FormulaVertex,
    ValueVertex,
    EmptyVertex,
)


# ---------------------------------------------------------------------------
# CELL-01: CellAddress and A1 conversion
# ---------------------------------------------------------------------------

def test_col_to_letter_basic():
    assert col_to_letter(0) == 'A'
    assert col_to_letter(1) == 'B'
    assert col_to_letter(25) == 'Z'


def test_col_to_letter_multiletter():
    assert col_to_letter(26) == 'AA'
    assert col_to_letter(51) == 'AZ'
    assert col_to_letter(52) == 'BA'
    assert col_to_letter(701) == 'ZZ'
    assert col_to_letter(702) == 'AAA'


def test_letter_to_col_basic():
    assert letter_to_col('A') == 0
    assert letter_to_col('B') == 1
    assert letter_to_col('Z') == 25


def test_letter_to_col_multiletter():
    assert letter_to_col('AA') == 26
    assert letter_to_col('AZ') == 51
    assert letter_to_col('BA') == 52
    assert letter_to_col('ZZ') == 701
    assert letter_to_col('AAA') == 702


def test_letter_to_col_case_insensitive():
    assert letter_to_col('a') == 0
    assert letter_to_col('aa') == 26


def test_col_roundtrip():
    for n in [0, 1, 25, 26, 51, 52, 701, 702]:
        assert letter_to_col(col_to_letter(n)) == n


def test_parse_a1_basic():
    assert parse_a1('A1') == CellAddress(col=0, row=0)
    assert parse_a1('B2') == CellAddress(col=1, row=1)


def test_parse_a1_multiletter():
    assert parse_a1('AA1') == CellAddress(col=26, row=0)
    assert parse_a1('ZZ100') == CellAddress(col=701, row=99)


def test_parse_a1_invalid():
    with pytest.raises(ValueError):
        parse_a1('')
    with pytest.raises(ValueError):
        parse_a1('123')
    with pytest.raises(ValueError):
        parse_a1('A')


def test_to_a1():
    assert to_a1(CellAddress(0, 0)) == 'A1'
    assert to_a1(CellAddress(26, 0)) == 'AA1'
    assert to_a1(CellAddress(701, 99)) == 'ZZ100'


def test_a1_roundtrip():
    for addr_str in ['A1', 'Z1', 'AA1', 'AB3', 'ZZ100', 'AAA1']:
        assert to_a1(parse_a1(addr_str)) == addr_str


def test_cell_address_hashable():
    d = {CellAddress(0, 0): 'test'}
    assert d[CellAddress(0, 0)] == 'test'


def test_cell_address_equality():
    assert CellAddress(0, 0) == CellAddress(0, 0)
    assert CellAddress(0, 0) != CellAddress(1, 0)


# ---------------------------------------------------------------------------
# CELL-02: CellValue union — four variants
# ---------------------------------------------------------------------------

def test_cell_value_construction():
    assert NumberVal(42.0).value == 42.0
    assert StringVal("hello").value == "hello"
    assert BoolVal(True).value is True
    assert CellError('#DIV/0!').code == '#DIV/0!'


def classify_value(v) -> str:
    match v:
        case NumberVal(value=n):
            return "number"
        case StringVal(value=s):
            return "string"
        case BoolVal(value=b):
            return "bool"
        case CellError(code=c):
            return "error"
        case _:
            return "unknown"


def test_cell_value_pattern_match():
    assert classify_value(NumberVal(1.0)) == "number"
    assert classify_value(StringVal("hi")) == "string"
    assert classify_value(BoolVal(False)) == "bool"
    assert classify_value(CellError('#REF!')) == "error"


def test_cell_error_codes():
    for code in ['#DIV/0!', '#REF!', '#NAME?', '#VALUE!', '#CIRC!']:
        assert CellError(code).code == code


def test_cell_value_frozen():
    with pytest.raises(FrozenInstanceError):
        nv = NumberVal(1.0)
        nv.value = 2.0  # type: ignore
    with pytest.raises(FrozenInstanceError):
        sv = StringVal("a")
        sv.value = "b"  # type: ignore
    with pytest.raises(FrozenInstanceError):
        bv = BoolVal(True)
        bv.value = False  # type: ignore
    with pytest.raises(FrozenInstanceError):
        ce = CellError('#REF!')
        ce.code = '#NAME?'  # type: ignore


# ---------------------------------------------------------------------------
# CELL-03: Vertex types — FormulaVertex, ValueVertex, EmptyVertex
# ---------------------------------------------------------------------------

def test_vertex_types_distinct():
    fv = FormulaVertex(address=CellAddress(0, 0), formula='=A1+1')
    vv = ValueVertex(address=CellAddress(0, 0), value=NumberVal(1.0))
    ev = EmptyVertex(address=CellAddress(0, 0))
    assert type(fv) != type(vv)
    assert type(vv) != type(ev)
    assert type(fv) != type(ev)


def test_formula_vertex_computed_mutable():
    fv = FormulaVertex(address=CellAddress(0, 0), formula='=A1+1')
    assert fv.computed is None
    fv.computed = NumberVal(42.0)
    assert fv.computed == NumberVal(42.0)


def test_value_vertex_holds_cell_value():
    vv = ValueVertex(address=CellAddress(0, 0), value=NumberVal(10.0))
    assert vv.value == NumberVal(10.0)


def test_empty_vertex_has_address():
    ev = EmptyVertex(address=CellAddress(0, 0))
    assert ev.address == CellAddress(0, 0)


def classify_vertex(v) -> str:
    match v:
        case FormulaVertex(address=a, formula=f):
            return "formula"
        case ValueVertex(address=a, value=val):
            return "value"
        case EmptyVertex(address=a):
            return "empty"
        case _:
            return "unknown"


def test_vertex_pattern_match():
    fv = FormulaVertex(address=CellAddress(0, 0), formula='=SUM(A1:B3)')
    vv = ValueVertex(address=CellAddress(1, 0), value=StringVal("hello"))
    ev = EmptyVertex(address=CellAddress(2, 0))
    assert classify_vertex(fv) == "formula"
    assert classify_vertex(vv) == "value"
    assert classify_vertex(ev) == "empty"


# ---------------------------------------------------------------------------
# CELL-04: CellRef — cell reference with absolute/relative flags
# ---------------------------------------------------------------------------

def test_cell_ref_defaults():
    cr = CellRef(col=0, row=0)
    assert cr.col_absolute is False
    assert cr.row_absolute is False


def test_cell_ref_absolute_variants():
    cr1 = CellRef(0, 0, col_absolute=True, row_absolute=False)
    assert cr1.col_absolute is True
    assert cr1.row_absolute is False

    cr2 = CellRef(0, 0, col_absolute=False, row_absolute=True)
    assert cr2.col_absolute is False
    assert cr2.row_absolute is True

    cr3 = CellRef(0, 0, col_absolute=True, row_absolute=True)
    assert cr3.col_absolute is True
    assert cr3.row_absolute is True


def test_cell_ref_frozen():
    cr = CellRef(col=0, row=0)
    with pytest.raises(FrozenInstanceError):
        cr.col = 1  # type: ignore
