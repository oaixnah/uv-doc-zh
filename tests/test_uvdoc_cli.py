import json
from pathlib import Path

import pytest

from uvdoc_app import cli
from uvdoc_app.process import RunResult

from _fakes import FakePrompter, FakeRunner, make_ctx, make_ui


def test_parser_has_subcommands():
    parser = cli.build_parser()
    assert parser.parse_args(["status"]).command == "status"
    assert parser.parse_args(["translate", "--execute"]).execute is True
    assert parser.parse_args(["release", "0.13.15"]).version == "0.13.15"
    assert parser.parse_args(["pr", "--create"]).base == "main"


def test_no_args_non_tty_returns_help(capsys):
    code = cli.run([], ctx=make_ctx(Path("/tmp")), runner=FakeRunner(), ui=make_ui(FakePrompter()), stdin_isatty=False)
    assert code == 2
    assert "usage:" in capsys.readouterr().out


def test_status_json_subcommand(capsys, tmp_path):
    (tmp_path / "mkdocs.yml").write_text(
        'copyright: <span class="version">v0.9.9</span>\n', encoding="utf-8"
    )

    def handler(spec):
        argv = spec.argv
        if any("translate.py" in part for part in argv):
            Path(argv[argv.index("--json") + 1]).write_text(
                json.dumps({"stats": {"pages": 0, "sections": 0, "chars": 0}, "pages": []}),
                encoding="utf-8",
            )
            return RunResult(0)
        if "rev-parse" in argv and "--abbrev-ref" in argv:
            return RunResult(0, stdout="main\n")
        if "rev-parse" in argv and argv[-1] == "HEAD":
            return RunResult(0, stdout="abc\n")
        return RunResult(0)

    code = cli.run(
        ["status", "--json"],
        ctx=make_ctx(tmp_path),
        runner=FakeRunner(handler),
        ui=make_ui(FakePrompter()),
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["snapshot"]["version"] == "0.9.9"
    assert payload["snapshot"]["branch"] == "main"


def test_translate_subcommand_builds_expected_argv(tmp_path):
    runner = FakeRunner()
    code = cli.run(
        ["translate", "--dry-run", "--files", "concepts"],
        ctx=make_ctx(tmp_path),
        runner=runner,
        ui=make_ui(FakePrompter()),
    )
    assert code == 0
    argv = runner.argvs[0]
    assert any("translate.py" in part for part in argv)
    assert "--dry-run" in argv and "--files" in argv and "concepts" in argv


@pytest.mark.parametrize(
    "argv",
    [
        ["translate", "--execute", "--dry-run"],
        ["pr", "--list", "--merge", "1"],
        ["search-push", "--all", "--since", "0.13.15"],
        ["sync", "--generated-dir", ".upstream/generated", "--skip-generated"],
    ],
)
def test_conflicting_flags_exit_two(argv):
    with pytest.raises(SystemExit) as exc:
        cli.run(argv)
    assert exc.value.code == 2


def test_interactive_menu_exits(tmp_path):
    runner = FakeRunner()
    ui = make_ui(FakePrompter(selects=["退出"]))
    code = cli.run(
        [],
        ctx=make_ctx(tmp_path),
        runner=runner,
        ui=ui,
        stdin_isatty=True,
    )
    assert code == 0
    # 仪表盘会读取 git 状态，但不应执行任何翻译/同步脚本
    assert not any(
        any("translate.py" in part or "sync_upstream.py" in part for part in argv)
        for argv in runner.argvs
    )


def test_interactive_menu_search_push_without_sitemap(tmp_path):
    runner = FakeRunner()
    ui = make_ui(FakePrompter(selects=["搜索引擎推送", "退出"]))
    code = cli.run(
        [],
        ctx=make_ctx(tmp_path),
        runner=runner,
        ui=ui,
        stdin_isatty=True,
    )
    assert code == 0
    assert runner.matching("push_changed_urls.py") == []
