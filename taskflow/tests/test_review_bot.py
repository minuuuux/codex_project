import subprocess

import review_bot


def test_main_prints_no_changes_without_codex(monkeypatch, capsys):
    def fake_get_staged_diff():
        return ""

    def fail_review_with_codex(diff):
        raise AssertionError("변경이 없으면 Codex를 호출하지 않아야 한다.")

    monkeypatch.setattr(review_bot, "get_staged_diff", fake_get_staged_diff)
    monkeypatch.setattr(review_bot, "review_with_codex", fail_review_with_codex)

    exit_code = review_bot.main()

    assert exit_code == 0
    assert capsys.readouterr().out == "리뷰할 변경 없음\n"


def test_main_prints_codex_review_and_saves_report(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)

    def fake_get_staged_diff():
        return "diff --git a/app.py b/app.py\n"

    def fake_review_with_codex(diff, model=None):
        assert diff == "diff --git a/app.py b/app.py\n"
        assert model == "gpt-5.5"
        return "HIGH: 인증 우회 가능성이 있습니다."

    monkeypatch.setattr(review_bot, "get_staged_diff", fake_get_staged_diff)
    monkeypatch.setattr(review_bot, "review_with_codex", fake_review_with_codex)

    exit_code = review_bot.main()

    assert exit_code == 0
    assert capsys.readouterr().out == "HIGH: 인증 우회 가능성이 있습니다.\n"
    assert (tmp_path / "review_report.md").read_text(
        encoding="utf-8"
    ) == "HIGH: 인증 우회 가능성이 있습니다.\n"


def test_main_uses_model_from_environment(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CODEX_REVIEW_MODEL", "gpt-test-review")

    def fake_get_staged_diff():
        return "diff --git a/app.py b/app.py\n"

    def fake_review_with_codex(diff, model=None):
        assert model == "gpt-test-review"
        return "리뷰 결과"

    monkeypatch.setattr(review_bot, "get_staged_diff", fake_get_staged_diff)
    monkeypatch.setattr(review_bot, "review_with_codex", fake_review_with_codex)

    exit_code = review_bot.main()

    assert exit_code == 0
    assert capsys.readouterr().out == "리뷰 결과\n"


def test_main_warns_when_changed_files_are_too_many(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CODEX_REVIEW_MAX_FILES", "1")

    def fake_get_staged_diff():
        return (
            "diff --git a/app.py b/app.py\n"
            "diff --git a/config.py b/config.py\n"
        )

    def fake_review_with_codex(diff, model=None):
        return "리뷰 결과"

    monkeypatch.setattr(review_bot, "get_staged_diff", fake_get_staged_diff)
    monkeypatch.setattr(review_bot, "review_with_codex", fake_review_with_codex)

    exit_code = review_bot.main()
    output = capsys.readouterr()

    assert exit_code == 0
    assert output.out == "리뷰 결과\n"
    assert "경고: 변경 파일이 2개입니다." in output.err


def test_main_reports_git_diff_failure(monkeypatch, capsys):
    def fake_get_staged_diff():
        raise subprocess.CalledProcessError(128, ["git", "diff", "--staged"])

    monkeypatch.setattr(review_bot, "get_staged_diff", fake_get_staged_diff)

    exit_code = review_bot.main()

    assert exit_code == 2
    assert "git diff --staged 실패" in capsys.readouterr().err
