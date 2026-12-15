from pathlib import Path

import pytest

from uvdoc_app import commands
from uvdoc_app.context import RepoContext


def make_ctx(tmp_path: Path) -> RepoContext:
    return RepoContext(
        root=tmp_path,
        scripts_dir=tmp_path / "scripts",
        python="/usr/bin/python3",
        launch_dir=tmp_path,
    )


def test_sync_argv_defaults(tmp_path):
    ctx = make_ctx(tmp_path)
    argv = commands.sync_argv(ctx)
    assert argv[0] == "/usr/bin/python3"
    assert argv[1] == str(tmp_path / "scripts/sync_upstream.py")
    assert argv[2:] == ["--ref", "latest"]
    assert "--prune" not in argv
    assert "--dry-run" not in argv


def test_sync_argv_options(tmp_path):
    ctx = make_ctx(tmp_path)
    argv = commands.sync_argv(
        ctx,
        ref="0.13.15",
        generated_dir=Path("/tmp/gen/docs"),
        dry_run=True,
        check=True,
        prune=True,
        no_version=True,
        allow_generated_pending=True,
    )
    assert argv[2:4] == ["--ref", "0.13.15"]
    assert "--generated-dir" in argv and "/tmp/gen/docs" in argv
    for flag in ("--dry-run", "--check", "--prune", "--no-version", "--allow-generated-pending"):
        assert flag in argv


def test_sync_argv_skip_generated(tmp_path):
    ctx = make_ctx(tmp_path)
    argv = commands.sync_argv(ctx, skip_generated=True)
    assert "--skip-generated" in argv
    assert "--generated-dir" not in argv


def test_translate_argv_mode_exclusive(tmp_path):
    ctx = make_ctx(tmp_path)
    argv = commands.translate_argv(ctx)
    assert "--dry-run" in argv and "--execute" not in argv

    argv = commands.translate_argv(
        ctx, execute=True, files=["concepts"], targets=["concepts/a.md"], model="sonnet"
    )
    assert "--execute" in argv and "--dry-run" not in argv
    assert argv[argv.index("--files") + 1 : argv.index("--files") + 2] == ["concepts"]
    assert "--targets" in argv and "concepts/a.md" in argv
    assert "--model" in argv and "sonnet" in argv
    assert "--allow-drift" not in argv
    assert "--seed" not in argv

    with pytest.raises(ValueError):
        commands.translate_argv(ctx, execute=True, dry_run=True)


def test_check_and_push_argv(tmp_path):
    ctx = make_ctx(tmp_path)
    argv = commands.check_argv(
        ctx,
        changed_from="origin/main",
        build=True,
        strict_links=True,
        json_path=Path("/tmp/check.json"),
        quiet=True,
    )
    assert "--changed-from" in argv and "--build" in argv
    assert "--strict-links" in argv and "--json" in argv and "--quiet" in argv

    argv = commands.push_argv(ctx, since="0.13.15", dry_run=True, max_google=10)
    assert "--since" in argv and "0.13.15" in argv and "--dry-run" in argv
    assert "--max-google" in argv and "10" in argv
    argv = commands.push_argv(ctx, all_=True)
    assert "--all" in argv and "--since" not in argv


def test_build_and_test_argv(tmp_path):
    ctx = make_ctx(tmp_path)
    assert commands.build_argv(ctx) == ["/usr/bin/python3", "-m", "mkdocs", "build", "--strict"]
    assert commands.pytest_argv(ctx) == ["/usr/bin/python3", "-m", "pytest", "-q"]
