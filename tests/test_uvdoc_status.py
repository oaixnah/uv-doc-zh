import json
from pathlib import Path

from uvdoc_app.context import RepoContext
from uvdoc_app.process import RunResult
from uvdoc_app.status import (
    collect_status,
    format_summary,
    parse_mkdocs_version,
)

from _fakes import FakeRunner


def make_ctx(tmp_path: Path) -> RepoContext:
    return RepoContext(tmp_path, tmp_path / "scripts", "/usr/bin/python3", tmp_path)


def test_parse_mkdocs_version():
    text = 'copyright: <span class="version">v0.13.15</span> <a>x</a>'
    assert parse_mkdocs_version(text) == "0.13.15"
    assert parse_mkdocs_version("nothing") is None


def test_collect_status(tmp_path):
    (tmp_path / "mkdocs.yml").write_text(
        'copyright: <span class="version">v0.13.15</span>\n', encoding="utf-8"
    )
    (tmp_path / ".upstream").mkdir()
    (tmp_path / ".upstream/state.json").write_text(
        json.dumps({"ref": "0.13.15", "local_base_commit": "5b14c06"}), encoding="utf-8"
    )
    (tmp_path / ".translate").mkdir()
    (tmp_path / ".translate/state.json").write_text(
        json.dumps({"source_ref": "0.13.15"}), encoding="utf-8"
    )
    (tmp_path / ".upstream/sync-report.json").write_text(
        json.dumps({"summary": {"changed": 1}}), encoding="utf-8"
    )

    def handler(spec):
        argv = spec.argv
        if "status" in argv and "--porcelain" in argv:
            return RunResult(0, stdout="")
        if "rev-parse" in argv and "--abbrev-ref" in argv:
            return RunResult(0, stdout="main\n")
        if "rev-parse" in argv and argv[-1] == "HEAD":
            return RunResult(0, stdout="abc1234567\n")
        if "tag" in argv:
            return RunResult(0, stdout="0.12.0\n0.13.15\n")
        return RunResult(0)

    snapshot = collect_status(make_ctx(tmp_path), FakeRunner(handler))
    assert snapshot.version == "0.13.15"
    assert snapshot.upstream_ref == "0.13.15"
    assert snapshot.local_base_commit == "5b14c06"
    assert snapshot.translate_ref == "0.13.15"
    assert snapshot.branch == "main"
    assert snapshot.dirty is False
    assert snapshot.recent_tags == ["0.12.0", "0.13.15"]
    assert snapshot.sync_summary == {"changed": 1}
    summary = format_summary(snapshot)
    assert "v0.13.15" in summary and "main" in summary and "干净" in summary


def test_collect_status_dirty(tmp_path):
    def handler(spec):
        if "status" in spec.argv:
            return RunResult(0, stdout=" M docs/a.md\n")
        if "rev-parse" in spec.argv and "--abbrev-ref" in spec.argv:
            return RunResult(0, stdout="feat\n")
        return RunResult(0)

    snapshot = collect_status(make_ctx(tmp_path), FakeRunner(handler))
    assert snapshot.dirty is True
    assert snapshot.branch == "feat"


def test_collect_status_reports_git_failure(tmp_path):
    def handler(spec):
        if "status" in spec.argv and "--porcelain" in spec.argv:
            return RunResult(128, stderr="fatal: index corrupt\n")
        return RunResult(0)

    snapshot = collect_status(make_ctx(tmp_path), FakeRunner(handler))
    assert snapshot.error == "fatal: index corrupt"
    summary = format_summary(snapshot)
    assert "工作区: 未知" in summary and "fatal: index corrupt" in summary
