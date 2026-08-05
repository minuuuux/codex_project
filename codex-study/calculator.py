# 기본 사칙연산과 거듭제곱을 처리하는 콘솔 계산기 모듈입니다.
SUPPORTED_OPERATORS = ("+", "-", "*", "**", "/")


class UnsupportedOperatorError(ValueError):
    """지원하지 않는 연산자를 입력했을 때 발생하는 예외입니다."""


def add(a, b):
    """두 값을 더한 결과를 반환합니다."""
    # 두 값을 더한 결과를 반환합니다.
    return a + b


def subtract(a, b):
    """첫 번째 값에서 두 번째 값을 뺀 결과를 반환합니다."""
    # 첫 번째 값에서 두 번째 값을 뺀 결과를 반환합니다.
    return a - b


def multiply(a, b):
    """두 값을 곱한 결과를 반환합니다."""
    # 두 값을 곱한 결과를 반환합니다.
    return a * b


def power(a, b):
    """첫 번째 값을 두 번째 값만큼 거듭제곱한 결과를 반환합니다."""
    # 첫 번째 값을 두 번째 값만큼 거듭제곱한 결과를 반환합니다.
    return a ** b


def divide(a, b):
    """첫 번째 값을 두 번째 값으로 나눈 결과를 반환합니다."""
    # 두 번째 값이 0이면 나눌 수 없으므로 예외를 발생시킵니다.
    if b == 0:
        raise ValueError("Cannot divide by zero")

    # 첫 번째 값을 두 번째 값으로 나눈 결과를 반환합니다.
    return a / b


def calculate(a, operator, b):
    """연산자에 맞는 계산 함수를 찾아 계산 결과를 반환합니다."""
    # 연산자에 맞는 계산 함수를 호출합니다.
    operations = {
        "+": add,
        "-": subtract,
        "*": multiply,
        "**": power,
        "/": divide,
    }

    try:
        operation = operations[operator]
    except KeyError as error:
        raise UnsupportedOperatorError("Unsupported operator") from error

    return operation(a, b)


def main():
    """사용자 입력을 받아 계산 결과와 계산 기록을 출력합니다."""
    # 사용자에게 두 숫자와 연산자를 입력받아 계산 결과를 출력합니다.
    calculation_history = []

    try:
        first_number = float(input("첫 번째 숫자를 입력하세요: "))
        operator = input(f"연산자를 입력하세요 ({', '.join(SUPPORTED_OPERATORS)}): ")
        second_number = float(input("두 번째 숫자를 입력하세요: "))
        result = calculate(first_number, operator, second_number)
    except UnsupportedOperatorError:
        supported_operator_text = ", ".join(SUPPORTED_OPERATORS)
        print(f"지원하지 않는 연산자입니다. {supported_operator_text} 중 하나를 입력하세요.")
        return
    except ValueError as error:
        if str(error) == "Cannot divide by zero":
            print("0으로 나눌 수 없습니다.")
        else:
            print("잘못된 입력입니다. 숫자를 정확히 입력하세요.")
        return

    calculation_history.append(f"{first_number} {operator} {second_number} = {result}")

    print(f"결과: {result}")
    print("계산 기록:")
    for record in calculation_history:
        print(record)


if __name__ == "__main__":
    main()
