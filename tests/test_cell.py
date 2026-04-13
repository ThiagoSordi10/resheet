"""Tests for resheet/cell.py — CELL-01 through CELL-04 requirements."""
import pytest
from dataclasses import FrozenInstanceError

from resheet.cell import (
    CellAddress,
    col_to_letter,
    letter_to_col,
    parse_a1,
    to_a1,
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
