import pytest
from calculator import calculate
from grade_classifier import classify_grade


def test_calculator_operations():
    assert calculate(10, 5, "+") == 15
    assert calculate(10, 5, "-") == 5
    assert calculate(10, 5, "*") == 50
    assert calculate(10, 5, "/") == 2.0
    with pytest.raises(ZeroDivisionError):
        calculate(10, 0, "/")


def test_grade_classifier():
    assert classify_grade(92) == "A"
    assert classify_grade(85) == "B"
    assert classify_grade(75) == "C"
    assert classify_grade(65) == "D"
    assert classify_grade(40) == "F"
    with pytest.raises(ValueError):
        classify_grade(105)
