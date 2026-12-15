"""对现有维护脚本、Git 与 gh 的执行封装。"""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path
from typing import Mapping, Sequence

import yaml

from .commands import (
    BUILD_ENV,
    PR_BASE_BRANCH,
    build_argv,
    check_argv,
    pytest_argv,
    push_argv,
    sync_argv,
    translate_argv,
)
from .context import RepoContext
from .process import Runner, RunResult, RunSpec
from .session import CheckReport, TranslationPreview


def run(ctx: RepoContext, runner: Runner, argv: Sequence[str], *, env=None, capture=False) -> RunResult:
    spec = RunSpec(argv=list(argv), cwd=ctx.root, env=env, capture=capture)
    return runner.run(spec)


# ---- 现有维护脚本 -------------------------------------------------------


def run_sync(
    ctx: RepoContext,
    runner: Runner,
    *,
    ref: str = "latest",
    generated_dir: Path | None = None,
    dry_run: bool = False,
    check: bool = False,
    prune: bool = False,
    no_version: bool = False,
    skip_generated: bool = False,
) -> RunResult:
    argv = sync_argv(
        ctx,
        ref=ref,
        generated_dir=generated_dir,
        dry_run=dry_run,
        check=check,
        prune=prune,
        no_version=no_version,
        skip_generated=skip_generated,
    )
    return run(ctx, runner, argv)


def preview_translation(
    ctx: RepoContext,
    runner: Runner,
    *,
    files: Sequence[str] | None = None,
    targets: Sequence[str] | None = None,
    base_ref: str | None = None,
) -> TranslationPreview:
    with tempfile.TemporaryDirectory(prefix="uvdoc-") as tmp:
        json_path = Path(tmp) / "translate.json"
        argv = translate_argv(
            ctx,
            files=files,
            targets=targets,
            dry_run=True,
            base_ref=base_ref,
            json_path=json_path,
        )
        result = run(ctx, runner, argv, capture=True)
        if not json_path.exists():
            return TranslationPreview(
                result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                error="未生成 dry-run 报告",
            )
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return TranslationPreview(
                result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                error=f"dry-run 报告解析失败：{exc}",
            )
        return TranslationPreview(
            result.returncode,
            stats=data.get("stats", {}),
            pages=data.get("pages", []),
            stdout=result.stdout,
            stderr=result.stderr,
        )


def run_translate(
    ctx: RepoContext,
    runner: Runner,
    *,
    files: Sequence[str] | None = None,
    targets: Sequence[str] | None = None,
    execute: bool = False,
    mock: bool = False,
    allow_drift: bool = False,
    model: str | None = None,
    max_budget_usd: float | None = None,
    base_ref: str | None = None,
) -> RunResult:
    argv = translate_argv(
        ctx,
        files=files,
        targets=targets,
        execute=execute,
        dry_run=not execute,
        mock=mock,
        allow_drift=allow_drift,
        model=model,
        max_budget_usd=max_budget_usd,
        base_ref=base_ref,
    )
    return run(ctx, runner, argv)


def run_check(
    ctx: RepoContext,
    runner: Runner,
    *,
    changed_from: str | None = None,
    build: bool = False,
    strict_links: bool = False,
) -> CheckReport:
    with tempfile.TemporaryDirectory(prefix="uvdoc-") as tmp:
        json_path = Path(tmp) / "check.json"
        argv = check_argv(
            ctx,
            changed_from=changed_from,
            build=build,
            strict_links=strict_links,
            json_path=json_path,
            quiet=True,
        )
        result = run(ctx, runner, argv, capture=True)
        if not json_path.exists():
            return CheckReport(
                result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                error="未生成 QA 报告",
            )
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return CheckReport(
                result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                error=f"QA 报告解析失败：{exc}",
            )
        return CheckReport(
            returncode=result.returncode,
            errors=int(data.get("errors", 0)),
            warnings=int(data.get("warnings", 0)),
            checked_pages=int(data.get("checked_pages", 0)),
            issues=list(data.get("issues", [])),
            warning_items=list(data.get("warning_items", [])),
            stdout=result.stdout,
            stderr=result.stderr,
        )


def run_build(ctx: RepoContext, runner: Runner, *, capture: bool = False) -> RunResult:
    return run(ctx, runner, build_argv(ctx), env=BUILD_ENV, capture=capture)


def run_tests(ctx: RepoContext, runner: Runner, *, capture: bool = False) -> RunResult:
    return run(ctx, runner, pytest_argv(ctx), capture=capture)


def run_search_push(
    ctx: RepoContext,
    runner: Runner,
    *,
    since: str | None = None,
    all_: bool = False,
    dry_run: bool = False,
    max_google: int | None = None,
) -> RunResult:
    argv = push_argv(ctx, since=since, all_=all_, dry_run=dry_run, max_google=max_google)
    return run(ctx, runner, argv)


# ---- 文件读取 -----------------------------------------------------------


def read_sync_report(root: Path) -> dict:
    try:
        data = json.loads((root / ".upstream/sync-report.json").read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def load_allowlist(root: Path) -> list[dict]:
    path = root / "translation-allowlist.yml"
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    except (OSError, yaml.YAMLError):
        return []
    if isinstance(data, dict):
        data = data.get("entries", [])
    return data if isinstance(data, list) else []


# ---- Git ----------------------------------------------------------------


def git(ctx: RepoContext, runner: Runner, *args: str, capture: bool = True) -> RunResult:
    return runner.run(RunSpec(argv=["git", *args], cwd=ctx.root, capture=capture))


def git_status_short(ctx: RepoContext, runner: Runner) -> str:
    return git(ctx, runner, "status", "--short").stdout


def git_diff_stat(ctx: RepoContext, runner: Runner) -> str:
    return git(ctx, runner, "diff", "--stat").stdout


def git_fetch(ctx: RepoContext, runner: Runner, branch: str = PR_BASE_BRANCH) -> RunResult:
    return git(ctx, runner, "fetch", "origin", branch)


def git_rev_parse(ctx: RepoContext, runner: Runner, ref: str) -> str | None:
    result = git(ctx, runner, "rev-parse", "--verify", ref)
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


def git_worktree_state(ctx: RepoContext, runner: Runner) -> bool | None:
    """返回 True（干净）、False（有改动）或 None（无法判断）。"""
    result = git(ctx, runner, "status", "--porcelain")
    if result.returncode != 0:
        return None
    return not result.stdout.strip()


def git_is_clean(ctx: RepoContext, runner: Runner) -> bool:
    return git_worktree_state(ctx, runner) is True


def git_switch_new_branch(ctx: RepoContext, runner: Runner, branch: str, start: str) -> RunResult:
    return git(ctx, runner, "switch", "-c", branch, start)


def git_add(ctx: RepoContext, runner: Runner, paths: Sequence[str]) -> RunResult:
    return git(ctx, runner, "add", "--", *paths)


def git_commit(ctx: RepoContext, runner: Runner, message: str) -> RunResult:
    return git(ctx, runner, "commit", "-m", message)


def git_push_branch(ctx: RepoContext, runner: Runner, branch: str) -> RunResult:
    return git(ctx, runner, "push", "-u", "origin", branch)


def git_tag_exists_local(ctx: RepoContext, runner: Runner, tag: str) -> bool:
    return git(ctx, runner, "rev-parse", "--verify", f"refs/tags/{tag}").returncode == 0


def git_tag_exists_remote(ctx: RepoContext, runner: Runner, tag: str) -> bool | None:
    """返回 True/False；无法查询远端时返回 None。"""
    result = git(ctx, runner, "ls-remote", "--tags", "origin", f"refs/tags/{tag}")
    if result.returncode != 0:
        return None
    return bool(result.stdout.strip())


def git_create_tag(ctx: RepoContext, runner: Runner, tag: str, target: str, message: str) -> RunResult:
    return git(ctx, runner, "tag", "-a", tag, "-m", message, target)


def git_push_tag(ctx: RepoContext, runner: Runner, tag: str) -> RunResult:
    return git(ctx, runner, "push", "origin", tag)


# ---- gh -----------------------------------------------------------------


def gh_installed() -> bool:
    return shutil.which("gh") is not None


def gh_authenticated(ctx: RepoContext, runner: Runner) -> bool:
    result = runner.run(RunSpec(argv=["gh", "auth", "status"], cwd=ctx.root, capture=True))
    return result.returncode == 0


class GhQueryError(RuntimeError):
    """gh 查询失败或返回了无法解析的数据。"""


def _gh_json(ctx: RepoContext, runner: Runner, args: Sequence[str]):
    result = runner.run(RunSpec(argv=["gh", *args], cwd=ctx.root, capture=True))
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise GhQueryError(detail or f"gh 命令失败（exit={result.returncode}）")
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise GhQueryError(f"gh 返回的 JSON 无法解析：{exc}") from exc


def gh_run_list(
    ctx: RepoContext,
    runner: Runner,
    *,
    workflow: str | None = None,
    limit: int = 15,
) -> list[dict] | None:
    fields = "databaseId,workflowName,displayTitle,status,conclusion,event,headBranch,headSha,createdAt,url"
    args = ["run", "list", "--limit", str(limit), "--json", fields]
    if workflow:
        args[1:1] = ["--workflow", workflow]
    try:
        data = _gh_json(ctx, runner, args)
    except GhQueryError:
        return None
    return data if isinstance(data, list) else None


def gh_workflow_run(
    ctx: RepoContext,
    runner: Runner,
    workflow: str,
    ref: str,
    fields: Mapping[str, str],
) -> RunResult:
    argv = ["gh", "workflow", "run", workflow, "--ref", ref]
    for key, value in fields.items():
        argv += ["-f", f"{key}={value}"]
    return run(ctx, runner, argv, capture=True)


def gh_run_watch(ctx: RepoContext, runner: Runner, run_id: str | int) -> RunResult:
    return run(ctx, runner, ["gh", "run", "watch", str(run_id), "--exit-status"])


def gh_run_log_failed(ctx: RepoContext, runner: Runner, run_id: str | int) -> RunResult:
    return run(ctx, runner, ["gh", "run", "view", str(run_id), "--log-failed"])


def gh_pr_list_open(ctx: RepoContext, runner: Runner, head: str | None = None) -> list[dict] | None:
    args = ["pr", "list", "--state", "open", "--json", "number,url,title,headRefName,baseRefName"]
    if head:
        args[2:2] = ["--head", head]
    try:
        data = _gh_json(ctx, runner, args)
    except GhQueryError:
        return None
    return data if isinstance(data, list) else None


def gh_pr_create(
    ctx: RepoContext,
    runner: Runner,
    *,
    head: str,
    title: str,
    body: str,
    base: str = PR_BASE_BRANCH,
    draft: bool = True,
) -> RunResult:
    argv = ["gh", "pr", "create", "--base", base, "--head", head, "--title", title, "--body", body]
    if draft:
        argv.append("--draft")
    return run(ctx, runner, argv, capture=True)


def gh_pr_view(ctx: RepoContext, runner: Runner, pr: str | int) -> dict | None:
    try:
        data = _gh_json(
            ctx,
            runner,
            [
                "pr",
                "view",
                str(pr),
                "--json",
                "number,url,title,state,headRefName,baseRefName,mergeStateStatus,statusCheckRollup",
            ],
        )
    except GhQueryError:
        return None
    return data if isinstance(data, dict) else None


def gh_pr_checks_live(ctx: RepoContext, runner: Runner, pr: str | int) -> RunResult:
    return run(ctx, runner, ["gh", "pr", "checks", str(pr), "--watch"])


def gh_pr_merge(
    ctx: RepoContext,
    runner: Runner,
    pr: str | int,
    *,
    method: str = "squash",
    subject: str | None = None,
    body: str | None = None,
) -> RunResult:
    flag = {"squash": "--squash", "merge": "--merge", "rebase": "--rebase"}.get(method)
    if flag is None:
        raise ValueError(f"未知合并方式：{method}")
    argv = ["gh", "pr", "merge", str(pr), flag]
    if subject:
        argv += ["--subject", subject]
    if body:
        argv += ["--body", body]
    return run(ctx, runner, argv, capture=True)
