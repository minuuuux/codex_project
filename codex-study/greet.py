# 사용자 이름을 입력받아 한국어와 영어 인사말을 출력하는 실행 파일입니다.
"""이름을 입력받아 인사하는 간단한 프로그램입니다."""

from utils import make_greeting

# 이름이 입력될 때까지 반복해서 입력받습니다.
while True:
    name = input("이름을 입력해 주세요: ").strip()

    if name:
        break

    print("이름을 입력해 주세요")

# 입력받은 이름을 넣어 인사말을 출력합니다.
print(make_greeting(name))
