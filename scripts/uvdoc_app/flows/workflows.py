"""GitHub Actions 列表、触发与等待。"""

from __future__ import annotations

from .. import actions
from ..commands import GH_WORKFLOW_SYNC
from ..context import RepoContext
from ..process import Runner
from ..session import Session
from ..ui import ConsoleUI
from .sync import gh_ready, trigger_sync_workflow


def run_workflows_flow(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    if not gh_ready(ctx, ui, runner):
        return
    while True:
        runs = actions.gh_run_list(ctx, runner, limit=10)
        if runs is None:
            ui.error("无法读取工作流运行列表")
            return
        rows = [
            (
                run.get("databaseId"),
                run.get("workflowName"),
                run.get("displayTitle", "")[:40],
                run.get("status"),
                run.get("conclusion") or "",
                run.get("headBranch") or "",
            )
            for run in runs
        ]
        ui.table("最近运行", ["ID", "工作流", "标题", "状态", "结果", "分支"], rows)
        choice = ui.select(
            "Actions 操作",
            ["等待指定运行", "查看失败日志", "触发 sync-upstream.yml", "返回"],
            default="返回",
        )
        if choice == "返回":
            return
        if choice == "等待指定运行":
            default_id = str(runs[0].get("databaseId")) if runs else ""
            run_id = ui.text("运行 ID", default=default_id)
            if run_id and ui.confirm(f"等待运行 {run_id}？", default=True):
                actions.gh_run_watch(ctx, runner, run_id)
        elif choice == "查看失败日志":
            run_id = ui.text("运行 ID", default="")
            if run_id:
                actions.gh_run_log_failed(ctx, runner, run_id)
        elif choice == "触发 sync-upstream.yml":
            branch = ui.text("工作流所在分支", default="main")
            ref = ui.text("上游版本（留空=最新 release）", default="")
            translate = ui.confirm("在 CI 中执行翻译？", default=False)
            dry_run = ui.confirm("只生成报告（不创建 PR）？", default=False)
            if not ui.confirm("确认触发？", default=False):
                continue
            run = trigger_sync_workflow(
                ctx,
                ui,
                runner,
                branch=branch,
                ref=ref,
                translate=translate,
                dry_run=dry_run,
            )
            if run is not None:
                ui.success(f"已触发运行 #{run.get('databaseId')}：{run.get('url', '')}")
                if ui.confirm("是否等待完成？", default=True):
                    actions.gh_run_watch(ctx, runner, run.get("databaseId"))
                session.invalidate_preview()
