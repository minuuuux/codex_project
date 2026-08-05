import pytest

from calculator import (
    UnsupportedOperatorError,
    add,
    calculate,
    divide,
    main,
    multiply,
    power,
    subtract,
)


def test_add():
    assert add(2, 3) == 5


def test_subtract():
    assert subtract(5, 3) == 2


def test_multiply():
    assert multiply(4, 3) == 12


def test_power():
    assert power(2, 3) == 8


def test_divide():
    assert divide(10, 2) == 5


def test_divide_by_zero_raises_value_error():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(10, 0)


def test_calculate_divide_by_zero_raises_value_error():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        calculate(10, "/", 0)


def test_calculate_supports_power_operator():
    assert calculate(3, "**", 2) == 9


@pytest.mark.parametrize(
    ("operator", "expected"),
    [
        ("+", 7),
        ("-", 3),
        ("*", 10),
        ("**", 25),
        ("/", 2.5),
    ],
)
def test_calculate_dispatches_supported_operators(operator, expected):
    assert calculate(5, operator, 2) == expected


def test_calculate_raises_unsupported_operator_error():
    with pytest.raises(UnsupportedOperatorError, match="Unsupported operator"):
        calculate(5, "%", 2)


def test_main_prints_calculation_history(monkeypatch, capsys):
    inputs = iter(["2", "**", "3"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()
    assert "결과: 8.0" in captured.out
    assert "계산 기록:" in captured.out
    assert "2.0 ** 3.0 = 8.0" in captured.out


def test_main_prints_unsupported_operator_message(monkeypatch, capsys):
    inputs = iter(["2", "%", "3"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()
    assert "지원하지 않는 연산자입니다." in captured.out
    assert "+, -, *, **, / 중 하나를 입력하세요." in captured.out


def test_main_prints_divide_by_zero_message(monkeypatch, capsys):
    inputs = iter(["2", "/", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()
    assert "0으로 나눌 수 없습니다." in captured.out


def test_main_prints_invalid_number_message(monkeypatch, capsys):
    inputs = iter(["not-a-number"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()
    assert "잘못된 입력입니다. 숫자를 정확히 입력하세요." in captured.out
