# 인사말 프로그램의 입력 흐름과 시간대별 메시지를 검증하는 테스트 파일입니다.
from datetime import datetime

from greet import get_time_message, main


def test_get_time_message_returns_morning_message():
    """아침 시간대에 맞는 메시지를 반환하는지 확인합니다."""
    assert get_time_message(9) == "상쾌한 아침입니다. 차분하게 하루를 시작해 보세요."


def test_get_time_message_returns_late_night_message():
    """늦은 밤 시간대에 맞는 메시지를 반환하는지 확인합니다."""
    assert get_time_message(23) == "늦은 시간입니다. 충분히 쉬면서 내일을 준비해 보세요."


def test_main_retries_empty_name_and_prints_time_message(monkeypatch, capsys):
    """빈 이름을 다시 입력받고 인사말과 시간대별 메시지를 출력하는지 확인합니다."""
    inputs = iter(["", "민우"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main(datetime(2026, 8, 5, 14, 0))

    captured = capsys.readouterr()
    assert "이름을 입력해 주세요" in captured.out
    assert "반가워요, 민우님!" in captured.out
    assert "Hello, 민우! Have a great day!" in captured.out
    assert "활기찬 오후입니다. 잠깐 숨을 고르고 다시 집중해 보세요." in captured.out
