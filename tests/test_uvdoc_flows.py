import json
from pathlib import Path

from uvdoc_app.flows import git_pr, quality, release, search_push, sync, translate
from uvdoc_app.process import RunResult
from uvdoc_app.session import Session

from _fakes import FakePrompter, FakeRunner, make_ctx, make_ui


def write_translate_report(spec) -> None:
    path = Path(spec.argv[spec.argv.index("--json") + 1])
    path.write_text(
        json.dumps(
            {
                "stats": {"pages": 1, "sections": 1, "blocks": 1, "chars": 5},
                "pages": [
                    {
                        "target": "concepts/a.md",
                        "source": "concepts/a.md",
                        "kind": "page",
                        "sections": ["s"],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )


def test_translate_flow_refuses_execute_without_confirm(tmp_path):
    def handler(spec):
        if any("translate.py" in part for part in spec.argv):
            write_translate_report(spec)
        return RunResult(0)

    runner = FakeRunner(handler)
    ui = make_ui(FakePrompter(selects=["全部待处理"], texts=[""], confirms=[False]))
    translate.run_translate_flow(make_ctx(tmp_path), ui, runner, Session())
    assert not any("--execute" in argv for argv in runner.argvs)


def test_translate_flow_executes_on_confirm(tmp_path):
    def handler(spec):
        if any("translate.py" in part for part in spec.argv) and "--dry-run" in spec.argv:
            write_translate_report(spec)
        return RunResult(0)

    runner = FakeRunner(handler)
    ui = make_ui(
        FakePrompter(
            selects=["全部待处理"],
            texts=[""],
            confirms=[True, False],
        )
    )
    translate.run_translate_flow(make_ctx(tmp_path), ui, runner, Session())
    execute = [argv for argv in runner.argvs if "--execute" in argv]
    assert len(execute) == 1
    assert "--dry-run" not in execute[0]


def test_sync_flow_blocks_dirty_tree(tmp_path):
    def handler(spec):
        if "status" in spec.argv:
            return RunResult(0, stdout=" M docs/a.md\n")
        return RunResult(0)

    runner = FakeRunner(handler)
    ui = make_ui(FakePrompter())  # 不应触发任何提示
    sync.run_sync_flow(make_ctx(tmp_path), ui, runner, Session())
    assert not any(any("sync_upstream.py" in part for part in argv) for argv in runner.argvs)


def test_sync_skip_generated_is_passed_explicitly(tmp_path):
    runner = FakeRunner()
    ui = make_ui(
        FakePrompter(
            selects=["本地同步", "跳过（保留现有生成页）"],
            texts=["0.13.15"],
            confirms=[True, False],
        )
    )
    sync.run_sync_flow(make_ctx(tmp_path), ui, runner, Session())
    preview = runner.matching("sync_upstream.py")
    assert preview
    assert "--skip-generated" in preview[0]
    assert "--generated-dir" not in preview[0]


def setup_release_tree(tmp_path, version: str = "0.13.15") -> None:
    (tmp_path / "mkdocs.yml").write_text(
        f'copyright: <span class="version">v{version}</span>\n', encoding="utf-8"
    )


def release_handler(
    tmp_path,
    *,
    fetch_rc: int = 0,
    ls_remote_rc: int = 0,
    status_out: str = "",
    head: str = "abc1234",
    target: str = "abc1234",
):
    calls = {"qa": 0}

    def handler(spec):
        argv = spec.argv
        if any("check_translation.py" in part for part in argv) and "--json" in argv:
            calls["qa"] += 1
            Path(argv[argv.index("--json") + 1]).write_text(
                json.dumps(
                    {
                        "errors": 0,
                        "warnings": 0,
                        "checked_pages": 1,
                        "issues": [],
                        "warning_items": [],
                    }
                ),
                encoding="utf-8",
            )
            return RunResult(0)
        if argv[:1] == ["git"] and "fetch" in argv:
            return RunResult(fetch_rc, stderr="network error" if fetch_rc else "")
        if "rev-parse" in argv and argv[-1] == "origin/main":
            return RunResult(0, stdout=f"{target}\n")
        if "rev-parse" in argv and argv[-1] == "HEAD":
            return RunResult(0, stdout=f"{head}\n")
        if "rev-parse" in argv and "refs/tags/" in argv[-1]:
            return RunResult(1)
        if "status" in argv and "--porcelain" in argv:
            return RunResult(0, stdout=status_out)
        if "ls-remote" in argv:
            return RunResult(ls_remote_rc, stderr="network error" if ls_remote_rc else "")
        return RunResult(0)

    return handler, calls


def test_release_checks_pass_and_no_tag_created(tmp_path):
    setup_release_tree(tmp_path)
    handler, _ = release_handler(tmp_path)
    runner = FakeRunner(handler)
    checks, target = release.collect_release_checks(make_ctx(tmp_path), runner, Session(), "0.13.15")
    assert target == "abc1234"
    assert not any(item.blocking for item in checks)
    assert not any("tag" in argv for argv in runner.argvs if argv[:1] == ["git"] and "--verify" not in argv)


def test_release_rejects_site_version_mismatch(tmp_path):
    setup_release_tree(tmp_path, version="0.13.14")
    handler, _ = release_handler(tmp_path)
    checks, _ = release.collect_release_checks(
        make_ctx(tmp_path), FakeRunner(handler), Session(), "0.13.15"
    )
    assert any(item.name == "站点版本" and item.blocking for item in checks)


def test_release_blocks_on_fetch_failure(tmp_path):
    setup_release_tree(tmp_path)
    handler, _ = release_handler(tmp_path, fetch_rc=1)
    checks, target = release.collect_release_checks(
        make_ctx(tmp_path), FakeRunner(handler), Session(), "0.13.15"
    )
    assert target is None
    assert any(item.name == "目标分支" and item.blocking for item in checks)


def test_release_blocks_on_remote_tag_probe_failure(tmp_path):
    setup_release_tree(tmp_path)
    handler, _ = release_handler(tmp_path, ls_remote_rc=128)
    checks, _ = release.collect_release_checks(
        make_ctx(tmp_path), FakeRunner(handler), Session(), "0.13.15"
    )
    assert any(item.name == "标签" and item.blocking for item in checks)


def test_release_runs_full_qa_instead_of_reusing_changed_gate(tmp_path):
    setup_release_tree(tmp_path)
    handler, calls = release_handler(tmp_path)
    session = Session()
    session.record_gate("abc1234", "qa", True, scope="changed")
    checks, _ = release.collect_release_checks(
        make_ctx(tmp_path), FakeRunner(handler), session, "0.13.15"
    )
    assert calls["qa"] == 1
    assert session.gate("abc1234", "qa") is not None
    assert not any(item.name == "质量门禁" and item.blocking for item in checks)


def test_dirty_quality_gate_is_not_cached(tmp_path):
    def handler(spec):
        argv = spec.argv
        if any("check_translation.py" in part for part in argv) and "--json" in argv:
            Path(argv[argv.index("--json") + 1]).write_text(
                json.dumps(
                    {
                        "errors": 0,
                        "warnings": 0,
                        "checked_pages": 1,
                        "issues": [],
                        "warning_items": [],
                    }
                ),
                encoding="utf-8",
            )
            return RunResult(0)
        if argv[:1] == ["git"] and "status" in argv:
            return RunResult(0, stdout=" M docs/a.md\n")
        if "rev-parse" in argv and argv[-1] == "HEAD":
            return RunResult(0, stdout="abc1234\n")
        return RunResult(0)

    session = Session()
    ui = make_ui(FakePrompter(selects=["全量检查", "返回"]))
    quality.run_quality_flow(
        make_ctx(tmp_path), ui, FakeRunner(handler), session
    )
    assert session.gate("abc1234", "qa") is None


def test_trigger_sync_workflow_ignores_old_run(tmp_path):
    calls = {"n": 0}
    old = {"databaseId": 1, "event": "workflow_dispatch", "headBranch": "main", "url": "u1"}
    new = {"databaseId": 2, "event": "workflow_dispatch", "headBranch": "main", "url": "u2"}

    def handler(spec):
        argv = spec.argv
        if "run" in argv and "list" in argv:
            calls["n"] += 1
            runs = [old] if calls["n"] == 1 else [new, old]
            return RunResult(0, stdout=json.dumps(runs))
        return RunResult(0)

    runner = FakeRunner(handler)
    run = sync.trigger_sync_workflow(
        make_ctx(tmp_path),
        make_ui(FakePrompter()),
        runner,
        branch="main",
        ref="0.13.15",
        translate=False,
        dry_run=False,
        poll_attempts=2,
        poll_interval=0,
    )
    assert run is not None and run["databaseId"] == 2


def test_trigger_sync_workflow_aborts_when_before_list_fails(tmp_path):
    def handler(spec):
        if "run" in spec.argv and "list" in spec.argv:
            return RunResult(1, stderr="auth failed")
        return RunResult(0)

    runner = FakeRunner(handler)
    run = sync.trigger_sync_workflow(
        make_ctx(tmp_path),
        make_ui(FakePrompter()),
        runner,
        branch="main",
        ref="0.13.15",
        translate=False,
        dry_run=False,
        poll_attempts=1,
        poll_interval=0,
    )
    assert run is None
    assert not any("workflow" in argv and "run" in argv for argv in runner.argvs)


def test_trigger_sync_workflow_not_found(tmp_path):
    old = [{"databaseId": 1, "event": "workflow_dispatch", "headBranch": "main"}]

    def handler(spec):
        if "run" in spec.argv and "list" in spec.argv:
            return RunResult(0, stdout=json.dumps(old))
        return RunResult(0)

    run = sync.trigger_sync_workflow(
        make_ctx(tmp_path),
        make_ui(FakePrompter()),
        FakeRunner(handler),
        branch="main",
        ref="0.13.15",
        translate=False,
        dry_run=False,
        poll_attempts=1,
        poll_interval=0,
    )
    assert run is None


def test_summarize_checks():
    failed = {"statusCheckRollup": [{"name": "check", "status": "COMPLETED", "conclusion": "FAILURE"}]}
    pending = {"statusCheckRollup": [{"name": "check", "status": "IN_PROGRESS"}]}
    passed = {"statusCheckRollup": [{"name": "check", "status": "COMPLETED", "conclusion": "SUCCESS"}]}
    assert git_pr.summarize_checks(failed)[0] is False
    assert git_pr.summarize_checks(pending)[0] is False
    assert git_pr.summarize_checks(passed)[0] is True
    assert git_pr.summarize_checks({"statusCheckRollup": []})[0] is False

    legacy_failed = {"statusCheckRollup": [{"context": "legacy", "state": "FAILURE"}]}
    ok, detail = git_pr.summarize_checks(legacy_failed)
    assert ok is False
    assert "失败" in detail and "未完成" not in detail
    assert git_pr.summarize_checks(
        {"statusCheckRollup": [{"context": "legacy", "state": "SUCCESS"}]}
    )[0] is True
    ok, detail = git_pr.summarize_checks(
        {"statusCheckRollup": [{"context": "legacy", "state": "PENDING"}]}
    )
    assert ok is False and "未完成" in detail


def test_search_push_blocks_without_sitemap(tmp_path):
    runner = FakeRunner()
    ui = make_ui(FakePrompter())
    search_push.run_search_push_flow(make_ctx(tmp_path), ui, runner, Session())
    assert runner.argvs == []
