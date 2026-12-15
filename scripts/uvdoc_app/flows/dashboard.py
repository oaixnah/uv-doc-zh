"""状态与报告：仪表盘、待翻译预览、同步报告、allowlist。"""

from __future__ import annotations

from ..actions import load_allowlist, preview_translation, read_sync_report
from ..context import RepoContext
from ..process import Runner
from ..session import Session
from ..status import collect_status, format_summary
from ..ui import ConsoleUI


def render_dashboard(ui: ConsoleUI, ctx: RepoContext, runner: Runner, session: Session):
    snapshot = collect_status(ctx, runner)
    if session.preview is not None and session.preview.ok:
        stats = session.preview.stats
        pending = f"{stats.get('pages', 0)} 页 / {stats.get('sections', 0)} 节"
    else:
        pending = "未刷新（在“状态与报告”中刷新）"
    body = format_summary(snapshot) + f"\n待翻译: {pending}"
    ui.panel("uv-doc-zh 维护台", body)
    return snapshot


def show_preview(ui: ConsoleUI, preview) -> None:
    if preview.error:
        ui.error(preview.error)
        if preview.stderr:
            ui.print(preview.stderr.strip())
        return
    stats = preview.stats or {}
    ui.info(
        f"待翻译：{stats.get('pages', 0)} 页 / {stats.get('sections', 0)} 节 / "
        f"{stats.get('blocks', 0)} 块 / 约 {stats.get('chars', 0)} 字符"
    )
    rows = [
        (
            page.get("target", ""),
            page.get("source", ""),
            page.get("kind", ""),
            len(page.get("sections", [])),
        )
        for page in preview.pages
    ]
    if rows:
        ui.table("待翻译页面", ["目标页", "源文件", "类型", "章节数"], rows)


def run_dashboard(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    render_dashboard(ui, ctx, runner, session)
    while True:
        choice = ui.select(
            "查看",
            ["刷新待翻译预览", "查看待翻译页面", "查看同步报告", "查看 allowlist", "返回"],
            default="返回",
        )
        if choice == "返回":
            return
        if choice == "刷新待翻译预览":
            session.preview = preview_translation(ctx, runner)
            show_preview(ui, session.preview)
        elif choice == "查看待翻译页面":
            if session.preview is None:
                session.preview = preview_translation(ctx, runner)
            show_preview(ui, session.preview)
        elif choice == "查看同步报告":
            report = read_sync_report(ctx.root)
            if not report:
                ui.warn("未找到 .upstream/sync-report.json")
                continue
            ui.panel(
                "同步报告",
                f"ref: {report.get('ref')}\nsummary: {report.get('summary')}\n"
                f"warnings: {len(report.get('warnings', []))}",
            )
            files = report.get("files", {})
            rows = [
                (rel, info.get("status", ""), len(info.get("sections", [])))
                for rel, info in files.items()
                if info.get("status") != "unchanged"
            ]
            if rows:
                ui.table("变化文件", ["文件", "状态", "变化章节"], rows[:50])
        elif choice == "查看 allowlist":
            entries = load_allowlist(ctx.root)
            rows = [
                (
                    entry.get("rule", ""),
                    entry.get("path", ""),
                    entry.get("reason", ""),
                    entry.get("expires", ""),
                )
                for entry in entries
            ]
            ui.table("translation-allowlist.yml", ["规则", "路径", "理由", "过期"], rows)
