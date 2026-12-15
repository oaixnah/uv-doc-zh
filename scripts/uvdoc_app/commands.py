"""纯函数：构造调用现有维护脚本/Git/gh 的参数数组。"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from .context import RepoContext

BUILD_ENV = {
    "UV_ANALYTICS_PROVIDER": "",
    "UV_GOOGLE_ANALYTICS_KEY": "",
    "UV_CLARITY_PROJECT_ID": "",
}

GH_WORKFLOW_SYNC = "sync-upstream.yml"
GH_WORKFLOW_CI = "ci.yml"
PR_BASE_BRANCH = "main"


def _script(ctx: RepoContext, name: str) -> list[str]:
    return [ctx.python, str(ctx.script(name))]


def sync_argv(
    ctx: RepoContext,
    *,
    ref: str = "latest",
    generated_dir: Path | None = None,
    dry_run: bool = False,
    check: bool = False,
    prune: bool = False,
    no_version: bool = False,
    allow_generated_pending: bool = False,
    skip_generated: bool = False,
) -> list[str]:
    argv = _script(ctx, "sync_upstream.py") + ["--ref", ref]
    if generated_dir is not None:
        argv += ["--generated-dir", str(generated_dir)]
    if skip_generated:
        argv.append("--skip-generated")
    if dry_run:
        argv.append("--dry-run")
    if check:
        argv.append("--check")
    if allow_generated_pending:
        argv.append("--allow-generated-pending")
    if prune:
        argv.append("--prune")
    if no_version:
        argv.append("--no-version")
    return argv


def translate_argv(
    ctx: RepoContext,
    *,
    files: Sequence[str] | None = None,
    targets: Sequence[str] | None = None,
    execute: bool = False,
    dry_run: bool = False,
    seed: bool = False,
    mock: bool = False,
    allow_drift: bool = False,
    model: str | None = None,
    max_budget_usd: float | None = None,
    base_ref: str | None = None,
    json_path: Path | None = None,
) -> list[str]:
    if execute and dry_run:
        raise ValueError("--execute 与 --dry-run 不能同时使用")
    argv = _script(ctx, "translate.py")
    if seed:
        argv.append("--seed")
    elif execute:
        argv.append("--execute")
    else:
        argv.append("--dry-run")
    if files:
        argv += ["--files", *files]
    if targets:
        argv += ["--targets", *targets]
    if mock:
        argv.append("--mock")
    if allow_drift:
        argv.append("--allow-drift")
    if model:
        argv += ["--model", model]
    if max_budget_usd is not None:
        argv += ["--max-budget-usd", str(max_budget_usd)]
    if base_ref:
        argv += ["--base-ref", base_ref]
    if json_path is not None:
        argv += ["--json", str(json_path)]
    return argv


def check_argv(
    ctx: RepoContext,
    *,
    changed_from: str | None = None,
    build: bool = False,
    strict_links: bool = False,
    json_path: Path | None = None,
    quiet: bool = False,
) -> list[str]:
    argv = _script(ctx, "check_translation.py")
    if changed_from:
        argv += ["--changed-from", changed_from]
    if build:
        argv.append("--build")
    if strict_links:
        argv.append("--strict-links")
    if json_path is not None:
        argv += ["--json", str(json_path)]
    if quiet:
        argv.append("--quiet")
    return argv


def build_argv(ctx: RepoContext) -> list[str]:
    return [ctx.python, "-m", "mkdocs", "build", "--strict"]


def pytest_argv(ctx: RepoContext) -> list[str]:
    return [ctx.python, "-m", "pytest", "-q"]


def push_argv(
    ctx: RepoContext,
    *,
    since: str | None = None,
    all_: bool = False,
    dry_run: bool = False,
    max_google: int | None = None,
    strict: bool = False,
) -> list[str]:
    argv = _script(ctx, "push_changed_urls.py")
    if all_:
        argv.append("--all")
    elif since:
        argv += ["--since", since]
    if dry_run:
        argv.append("--dry-run")
    if max_google is not None:
        argv += ["--max-google", str(max_google)]
    if strict:
        argv.append("--strict")
    return argv
