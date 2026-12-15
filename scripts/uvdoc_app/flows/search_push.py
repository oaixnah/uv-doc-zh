"""搜索引擎人工补推流程。"""

from __future__ import annotations

import os
from pathlib import Path

from .. import actions, preflight
from ..context import RepoContext
from ..process import Runner
from ..session import Session
from ..ui import ConsoleUI


def run_search_push_flow(
    ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session
) -> None:
    sitemap = ctx.root / "site/sitemap.xml"
    if not sitemap.exists():
        ui.error("未找到 site/sitemap.xml；请先完成构建或由部署工作流生成站点后再推送")
        return
    creds = preflight.check_credentials(os.environ)
    ui.show_checks([creds])

    mode = ui.select(
        "推送范围",
        ["增量（自动使用上一 tag）", "增量（指定基线）", "全量（--all）", "返回"],
        default="增量（自动使用上一 tag）",
    )
    if mode == "返回":
        return
    all_ = mode.startswith("全量")
    since = None
    if mode == "增量（指定基线）":
        since = ui.text("基线 tag/commit", default="")
        if not since:
            return

    preview_args = {"since": since, "all_": all_, "dry_run": True}
    ui.rule("推送预览（dry-run）")
    preview = actions.run_search_push(ctx, runner, **preview_args)
    if preview.returncode != 0:
        ui.error(f"推送预览失败（exit={preview.returncode}）")
        return
    if creds.blocking:
        ui.error("未配置任何搜索凭据，无法执行真实推送")
        return
    if all_ and not ui.confirm(
        "全量推送会影响 sitemap 中的所有 URL 并消耗配额，确认继续？", default=False
    ):
        return
    if not ui.confirm("确认真实推送？", default=False):
        return
    result = actions.run_search_push(ctx, runner, since=since, all_=all_, dry_run=False)
    if result.returncode != 0:
        ui.error(f"推送失败（exit={result.returncode}）")
    else:
        ui.success("推送完成")
