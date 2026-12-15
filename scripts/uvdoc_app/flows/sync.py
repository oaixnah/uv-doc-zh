"""同步上游交互流程（本地 / CI）。"""

from __future__ import annotations

import time
from pathlib import Path

from .. import actions, preflight
from ..commands import GH_WORKFLOW_SYNC
from ..context import RepoContext
from ..process import Runner
from ..session import Session
from ..ui import ConsoleUI


def gh_ready(ctx: RepoContext, ui: ConsoleUI, runner: Runner) -> bool:
    installed = actions.gh_installed()
    authenticated = installed and actions.gh_authenticated(ctx, runner)
    checks = [preflight.check_gh(installed=installed, authenticated=authenticated)]
    ui.show_checks(checks)
    return not preflight.has_failures(checks)


def trigger_sync_workflow(
    ctx: RepoContext,
    ui: ConsoleUI,
    runner: Runner,
    *,
    branch: str,
    ref: str,
    translate: bool,
    dry_run: bool,
    poll_attempts: int = 10,
    poll_interval: float = 2.0,
) -> dict | None:
    before = actions.gh_run_list(ctx, runner, workflow=GH_WORKFLOW_SYNC, limit=30)
    if before is None:
        ui.error("无法读取工作流运行列表，已中止触发（未调用 gh workflow run）")
        return None
    before_ids = {str(run.get("databaseId")) for run in before}
    fields = {
        "ref": ref,
        "translate": "true" if translate else "false",
        "dry_run": "true" if dry_run else "false",
    }
    result = actions.gh_workflow_run(ctx, runner, GH_WORKFLOW_SYNC, branch, fields)
    if result.returncode != 0:
        ui.error(f"触发工作流失败：{result.stderr.strip() or result.stdout.strip()}")
        return None
    for attempt in range(poll_attempts):
        if poll_interval > 0 and attempt > 0:
            time.sleep(poll_interval)
        runs = actions.gh_run_list(ctx, runner, workflow=GH_WORKFLOW_SYNC, limit=30)
        if runs is None:
            continue
        new_runs = [
            run
            for run in runs
            if str(run.get("databaseId")) not in before_ids
            and run.get("event") == "workflow_dispatch"
            and run.get("headBranch") == branch
        ]
        if new_runs:
            return new_runs[0]
    ui.warn("工作流已触发，但未在等待时间内定位到新的运行，请到 Actions 页面查看")
    return None


def _local_sync(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    ref = ui.text("上游版本（tag/commit，latest 表示最新 release）", default="latest")
    if not ref:
        return
    choice = ui.select(
        "reference 生成文件来源",
        ["跳过（保留现有生成页）", "使用 .upstream/generated", "指定目录", "返回"],
        default="使用 .upstream/generated",
    )
    if choice == "返回":
        return
    generated_dir: Path | None = None
    skip_generated = False
    if choice == "跳过（保留现有生成页）":
        skip_generated = True
        ui.warn(
            "将跳过 reference/cli、settings、environment、preview-features 四个生成页，"
            "它们会保留旧内容"
        )
        if not ui.confirm("仍继续？", default=False):
            return
    elif choice == "使用 .upstream/generated":
        generated_dir = ctx.root / ".upstream/generated"
        check = preflight.check_generated_dir(generated_dir)
        ui.show_checks([check])
        if check.blocking and not ui.confirm("生成文件不完整，仍继续（保留旧生成页）？", default=False):
            return
    else:
        raw = ui.text("生成文件所在目录（包含 reference/ 的 docs 目录）", default="")
        if not raw:
            return
        generated_dir = ctx.resolve_path(raw)
        check = preflight.check_generated_dir(generated_dir)
        ui.show_checks([check])
        if check.blocking:
            return

    ui.rule("上游同步预览（dry-run）")
    preview = actions.run_sync(
        ctx,
        runner,
        ref=ref,
        generated_dir=generated_dir,
        dry_run=True,
        skip_generated=skip_generated,
    )
    if preview.returncode != 0:
        ui.error(f"同步预览失败（exit={preview.returncode}）")
        return
    if not ui.confirm(f"确认写入 source/ 并更新状态与版本号（{ref}）？", default=False):
        return
    ui.rule("执行同步")
    result = actions.run_sync(
        ctx,
        runner,
        ref=ref,
        generated_dir=generated_dir,
        skip_generated=skip_generated,
    )
    if result.returncode != 0:
        ui.error(f"同步失败（exit={result.returncode}）")
        return
    report = actions.read_sync_report(ctx.root)
    summary = report.get("summary", {})
    ui.panel(
        "同步完成",
        f"ref: {report.get('ref', {}).get('tag', ref)}\n"
        f"summary: {summary}\nwarnings: {len(report.get('warnings', []))}",
    )
    for warning in report.get("warnings", [])[:5]:
        ui.warn(warning)
    session.invalidate_preview()
    session.invalidate_gates()
    ui.info("下一步可进入“翻译待处理内容”或查看同步报告")


def _ci_sync(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    if not gh_ready(ctx, ui, runner):
        return
    branch = ui.text("执行工作流的分支（需已包含 sync-upstream.yml）", default="main")
    ref = ui.text("上游版本（留空表示最新 release）", default="")
    translate = ui.confirm("在 CI 中执行翻译？（需要 ANTHROPIC_API_KEY）", default=False)
    dry_run = ui.confirm("只生成报告（不创建 PR）？", default=False)
    ui.panel(
        "即将触发 GitHub Actions",
        f"workflow: {GH_WORKFLOW_SYNC}\nbranch: {branch}\nref: {ref or 'latest'}\n"
        f"translate: {translate}\ndry_run: {dry_run}",
    )
    if not ui.confirm("确认触发？", default=False):
        return
    run = trigger_sync_workflow(
        ctx,
        ui,
        runner,
        branch=branch,
        ref=ref,
        translate=translate,
        dry_run=dry_run,
    )
    if run is None:
        return
    ui.success(
        f"已触发运行 #{run.get('databaseId')}：{run.get('url', '')}（{run.get('status')}）"
    )
    if ui.confirm("是否等待该运行完成？", default=True):
        actions.gh_run_watch(ctx, runner, run.get("databaseId"))
    if not dry_run:
        ui.info("运行成功后可在 GitHub 查看它创建的草稿 PR")
    session.invalidate_preview()


def run_sync_flow(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    worktree = actions.git_worktree_state(ctx, runner)
    if worktree is None:
        ui.error("无法读取工作区状态，已中止同步")
        return
    if not worktree:
        ui.error("工作区存在未提交改动，请先提交或清理后再同步上游")
        return
    mode = ui.select(
        "同步方式",
        ["本地同步", "CI 同步（dispatch workflow）", "返回"],
        default="本地同步",
    )
    if mode == "本地同步":
        _local_sync(ctx, ui, runner, session)
    elif mode == "CI 同步（dispatch workflow）":
        _ci_sync(ctx, ui, runner, session)
