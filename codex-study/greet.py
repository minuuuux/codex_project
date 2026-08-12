# 사용자 이름을 입력받아 한국어와 영어 인사말을 출력하는 실행 파일입니다.
"""이름을 입력받아 따뜻하게 인사하는 간단한 프로그램입니다."""

from datetime import datetime

from utils import make_greeting


def get_time_message(hour):
    """시간대에 맞는 짧은 응원 문구를 반환합니다."""
    # 현재 시각에 따라 자연스러운 한 줄 메시지를 선택합니다.
    if 5 <= hour < 12:
        return "상쾌한 아침입니다. 차분하게 하루를 시작해 보세요."
    if 12 <= hour < 18:
        return "활기찬 오후입니다. 잠깐 숨을 고르고 다시 집중해 보세요."
    if 18 <= hour < 22:
        return "편안한 저녁입니다. 오늘 해낸 일을 천천히 돌아보세요."

    return "늦은 시간입니다. 충분히 쉬면서 내일을 준비해 보세요."


def ask_name():
    """빈 이름이 들어오지 않을 때까지 사용자 이름을 입력받습니다."""
    # 이름이 입력될 때까지 반복해서 입력받습니다.
    while True:
        name = input("이름을 입력해 주세요: ").strip()

        if name:
            return name

        print("이름을 입력해 주세요")


def main(now=None):
    """사용자 이름을 받아 인사말과 시간대별 메시지를 출력합니다."""
    current_time = now or datetime.now()
    name = ask_name()

    # 입력받은 이름을 넣어 인사말과 추가 메시지를 출력합니다.
    print(make_greeting(name))
    print(get_time_message(current_time.hour))


if __name__ == "__main__":
    main()
