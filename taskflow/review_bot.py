#!/usr/bin/env python3
"""스테이징된 변경사항을 Codex로 리뷰하는 작은 CLI."""

import os
from pathlib import Path
import subprocess
import sys

DEFAULT_MODEL = "gpt-5.5"
DEFAULT_MAX_CHANGED_FILES = 20
REPORT_PATH = Path("review_report.md")


def get_staged_diff() -> str:
    """git index에 올라간 변경사항의 diff를 가져온다."""
    result = subprocess.run(
        ["git", "diff", "--staged"],
        capture_output=True,
        check=True,
        text=True,
    )
    return result.stdout


def get_review_model() -> str:
    """환경변수에서 리뷰 모델을 읽고, 없으면 기본 모델을 사용한다."""
    return os.environ.get("CODEX_REVIEW_MODEL", DEFAULT_MODEL)


def get_max_changed_files() -> int:
    """변경 파일 경고 기준을 환경변수에서 읽는다."""
    raw_limit = os.environ.get("CODEX_REVIEW_MAX_FILES")
    if raw_limit is None:
        return DEFAULT_MAX_CHANGED_FILES

    try:
        return int(raw_limit)
    except ValueError:
        return DEFAULT_MAX_CHANGED_FILES


def count_changed_files(diff: str) -> int:
    """diff 헤더를 기준으로 변경 파일 수를 센다."""
    return sum(1 for line in diff.splitlines() if line.startswith("diff --git "))


def build_too_many_files_warning(changed_files: int, max_changed_files: int) -> str:
    """변경 파일이 많을 때 보여줄 경고 문구를 만든다."""
    return (
        f"경고: 변경 파일이 {changed_files}개입니다. "
        f"{max_changed_files}개를 초과하면 리뷰 품질이 낮아질 수 있습니다."
    )


def build_review_prompt(diff: str) -> str:
    """Codex에게 전달할 리뷰 요청 문장을 만든다."""
    return (
        "아래 git diff는 커밋 직전 스테이징된 변경사항입니다.\n"
        "버그와 보안 위험을 중심으로 코드 리뷰를 해주세요.\n"
        "문제가 크거나 확실한 항목을 먼저 쓰고, 심각도 순으로 정리해주세요.\n"
        "스타일 취향이나 불필요한 리팩터링 제안은 제외해주세요.\n\n"
        "```diff\n"
        f"{diff}"
        "\n```"
    )


def review_with_codex(diff: str, model: str | None = None) -> str:
    """openai-codex SDK로 리뷰 thread를 열고 결과를 반환한다."""
    from openai_codex import Codex, Sandbox

    selected_model = model or get_review_model()
    with Codex() as codex:
        thread = codex.thread_start(model=selected_model, sandbox=Sandbox.read_only)
        result = thread.run(build_review_prompt(diff), sandbox=Sandbox.read_only)
        return result.final_response


def save_review_report(review: str) -> None:
    """리뷰 결과를 Markdown 파일로 저장한다."""
    REPORT_PATH.write_text(review + "\n", encoding="utf-8")


def main() -> int:
    """스테이징 diff를 확인하고 Codex 리뷰 결과를 콘솔에 출력한다."""
    try:
        diff = get_staged_diff()
    except subprocess.CalledProcessError as error:
        print(f"git diff --staged 실패: {error}", file=sys.stderr)
        return 2

    if not diff.strip():
        print("리뷰할 변경 없음")
        return 0

    changed_files = count_changed_files(diff)
    max_changed_files = get_max_changed_files()
    if changed_files > max_changed_files:
        print(
            build_too_many_files_warning(changed_files, max_changed_files),
            file=sys.stderr,
        )

    try:
        review = review_with_codex(diff, model=get_review_model())
    except ImportError:
        print("openai-codex 패키지가 필요합니다.", file=sys.stderr)
        return 2

    save_review_report(review)
    print(review)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
