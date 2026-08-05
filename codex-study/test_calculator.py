# 계산기 모듈의 연산 함수와 사용자 입력 흐름을 검증하는 테스트 파일입니다.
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
    """덧셈 함수가 두 값을 더하는지 확인합니다."""
    assert add(2, 3) == 5


def test_subtract():
    """뺄셈 함수가 두 값의 차를 반환하는지 확인합니다."""
    assert subtract(5, 3) == 2


def test_multiply():
    """곱셈 함수가 두 값을 곱하는지 확인합니다."""
    assert multiply(4, 3) == 12


def test_power():
    """거듭제곱 함수가 지수 계산을 수행하는지 확인합니다."""
    assert power(2, 3) == 8


def test_divide():
    """나눗셈 함수가 두 값을 나누는지 확인합니다."""
    assert divide(10, 2) == 5


def test_divide_by_zero_raises_value_error():
    """0으로 나누면 ValueError가 발생하는지 확인합니다."""
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(10, 0)


def test_calculate_divide_by_zero_raises_value_error():
    """계산 함수에서 0으로 나눌 때 ValueError가 발생하는지 확인합니다."""
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        calculate(10, "/", 0)


def test_calculate_supports_power_operator():
    """계산 함수가 거듭제곱 연산자를 지원하는지 확인합니다."""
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
    """지원하는 연산자별로 올바른 계산 함수를 호출하는지 확인합니다."""
    assert calculate(5, operator, 2) == expected


def test_calculate_raises_unsupported_operator_error():
    """지원하지 않는 연산자에 대해 전용 예외가 발생하는지 확인합니다."""
    with pytest.raises(UnsupportedOperatorError, match="Unsupported operator"):
        calculate(5, "%", 2)


def test_main_prints_calculation_history(monkeypatch, capsys):
    """메인 함수가 계산 결과와 기록을 출력하는지 확인합니다."""
    inputs = iter(["2", "**", "3"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()
    assert "결과: 8.0" in captured.out
    assert "계산 기록:" in captured.out
    assert "2.0 ** 3.0 = 8.0" in captured.out


def test_main_prints_unsupported_operator_message(monkeypatch, capsys):
    """메인 함수가 지원하지 않는 연산자 메시지를 출력하는지 확인합니다."""
    inputs = iter(["2", "%", "3"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()
    assert "지원하지 않는 연산자입니다." in captured.out
    assert "+, -, *, **, / 중 하나를 입력하세요." in captured.out


def test_main_prints_divide_by_zero_message(monkeypatch, capsys):
    """메인 함수가 0 나누기 오류 메시지를 출력하는지 확인합니다."""
    inputs = iter(["2", "/", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()
    assert "0으로 나눌 수 없습니다." in captured.out


def test_main_prints_invalid_number_message(monkeypatch, capsys):
    """메인 함수가 잘못된 숫자 입력 메시지를 출력하는지 확인합니다."""
    inputs = iter(["not-a-number"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()
    assert "잘못된 입력입니다. 숫자를 정확히 입력하세요." in captured.out
