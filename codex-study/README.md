# Codex Study

Python 기본 문법과 테스트 작성을 연습하는 작은 프로젝트입니다.

## 구성

- `calculator.py`: 덧셈, 뺄셈, 곱셈, 거듭제곱, 나눗셈을 지원하는 계산기 프로그램
- `test_calculator.py`: 계산기 함수와 CLI 출력에 대한 pytest 테스트
- `greet.py`: 이름을 입력받아 인사말을 출력하는 프로그램
- `utils.py`: 인사말 생성 유틸리티 함수
- `fastapi_depends_example.py`: FastAPI `Depends` 의존성 주입 예제
- `index.html`: 간단한 HTML 예제 파일

## 설치

Python 3.10 이상을 준비한 뒤, 프로젝트 루트에서 가상환경을 만들고 필요한 패키지를 설치합니다.

```bash
python -m venv codex-study/.venv
codex-study/.venv/bin/python -m pip install --upgrade pip
codex-study/.venv/bin/python -m pip install pytest fastapi uvicorn
```

이미 `codex-study` 디렉터리에 들어와 있다면 다음처럼 실행해도 됩니다.

```bash
python -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install pytest fastapi uvicorn
```

## 계산기 실행

```bash
python calculator.py
```

지원하는 연산자는 `+`, `-`, `*`, `**`, `/`입니다.

나눗셈에서 두 번째 값이 `0`이면 `ValueError`가 발생하며, CLI에서는 `0으로 나눌 수 없습니다.` 메시지를 출력합니다.

## 인사말 프로그램 실행

```bash
python greet.py
```

이름을 입력하면 한국어와 영어 인사말을 함께 출력합니다.

## FastAPI Depends 예제 실행

FastAPI와 Uvicorn이 설치되어 있다면 다음 명령으로 실행할 수 있습니다.

```bash
uvicorn fastapi_depends_example:app --reload
```

예시 요청:

```bash
curl "http://127.0.0.1:8000/books?category=programming&skip=0&limit=2"
```

## 테스트 실행

이 프로젝트에서는 가상환경의 Python으로 pytest를 실행합니다.

```bash
.venv/bin/python -m pytest
```
