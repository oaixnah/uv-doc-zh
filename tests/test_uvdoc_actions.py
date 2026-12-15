import json
from pathlib import Path

from uvdoc_app import actions
from uvdoc_app.context import RepoContext
from uvdoc_app.process import RunResult

from _fakes import FakeRunner


def make_ctx(tmp_path: Path) -> RepoContext:
    return RepoContext(tmp_path, tmp_path / "scripts", "/usr/bin/python3", tmp_path)


def _json_arg(argv: list[str]) -> Path:
    return Path(argv[argv.index("--json") + 1])


def test_preview_translation_reads_and_cleans_temp_report(tmp_path):
    seen_path = {}

    def handler(spec):
        path = _json_arg(spec.argv)
        seen_path["path"] = path
        path.write_text(
            json.dumps(
                {
                    "stats": {"pages": 1, "sections": 2, "blocks": 3, "chars": 10},
                    "pages": [{"target": "concepts/a.md", "source": "concepts/a.md", "sections": ["s"]}],
                }
            ),
            encoding="utf-8",
        )
        return RunResult(0)

    preview = actions.preview_translation(make_ctx(tmp_path), FakeRunner(handler))
    assert preview.ok
    assert preview.stats["pages"] == 1
    assert preview.pages[0]["target"] == "concepts/a.md"
    assert not seen_path["path"].exists()


def test_preview_translation_missing_report(tmp_path):
    preview = actions.preview_translation(make_ctx(tmp_path), FakeRunner(lambda spec: RunResult(0)))
    assert not preview.ok
    assert preview.error == "未生成 dry-run 报告"


def test_preview_translation_bad_json(tmp_path):
    def handler(spec):
        _json_arg(spec.argv).write_text("{bad", encoding="utf-8")
        return RunResult(0)

    preview = actions.preview_translation(make_ctx(tmp_path), FakeRunner(handler))
    assert not preview.ok
    assert "解析失败" in (preview.error or "")


def test_run_check_reads_report_on_exit_one(tmp_path):
    def handler(spec):
        _json_arg(spec.argv).write_text(
            json.dumps(
                {
                    "errors": 1,
                    "warnings": 2,
                    "checked_pages": 3,
                    "issues": [{"rule": "code-content", "path": "a.md", "message": "x"}],
                    "warning_items": [],
                }
            ),
            encoding="utf-8",
        )
        return RunResult(1)

    report = actions.run_check(make_ctx(tmp_path), FakeRunner(handler), changed_from="origin/main")
    assert not report.ok
    assert report.returncode == 1
    assert report.errors == 1 and report.warnings == 2
    assert report.issues[0]["rule"] == "code-content"


def test_run_check_missing_report(tmp_path):
    report = actions.run_check(make_ctx(tmp_path), FakeRunner(lambda spec: RunResult(2)))
    assert report.error == "未生成 QA 报告"
    assert not report.ok


def test_load_allowlist(tmp_path):
    (tmp_path / "translation-allowlist.yml").write_text(
        "entries:\n  - rule: x\n    path: y\n", encoding="utf-8"
    )
    assert actions.load_allowlist(tmp_path)[0]["rule"] == "x"
    assert actions.load_allowlist(tmp_path / "missing") == []


def test_gh_list_distinguishes_failure_from_empty(tmp_path):
    ctx = make_ctx(tmp_path)
    failed = actions.gh_run_list(ctx, FakeRunner(lambda spec: RunResult(1, stderr="auth failed")))
    assert failed is None
    empty = actions.gh_run_list(ctx, FakeRunner(lambda spec: RunResult(0, stdout="[]")))
    assert empty == []
    failed_prs = actions.gh_pr_list_open(
        ctx, FakeRunner(lambda spec: RunResult(0, stdout="{bad"))
    )
    assert failed_prs is None
