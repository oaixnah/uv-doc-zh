"""增量翻译交互流程。"""

from __future__ import annotations

from .. import actions
from ..context import RepoContext
from ..process import Runner
from ..session import Session
from ..ui import ConsoleUI
from .dashboard import show_preview
from .quality import run_quality_flow


def _preview_and_show(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session, **filters):
    preview = actions.preview_translation(ctx, runner, **filters)
    session.preview = preview
    show_preview(ui, preview)
    return preview


def run_translate_flow(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    if session.preview is None:
        preview = _preview_and_show(ctx, ui, runner, session)
    else:
        preview = session.preview
    if not preview.ok:
        if preview.error and not preview.pages:
            return
    pages = preview.pages
    if not pages:
        ui.success("没有待翻译内容")
        return

    scope = ui.select(
        "翻译范围",
        ["全部待处理", "按顶层目录", "自定义 source 路径", "选择目标页面", "返回"],
        default="全部待处理",
    )
    if scope == "返回":
        return

    files: list[str] | None = None
    targets: list[str] | None = None
    if scope == "按顶层目录":
        groups = sorted({page["source"].split("/")[0] for page in pages if page.get("source")})
        selected = ui.checkbox("选择目录", groups, checked=groups)
        if not selected:
            return
        files = selected
        preview = _preview_and_show(ctx, ui, runner, session, files=files)
        if not preview.ok or not preview.pages:
            return
    elif scope == "自定义 source 路径":
        raw = ui.text("source 相对路径（逗号或空格分隔）", default="")
        files = [part for part in raw.replace(",", " ").split() if part]
        if not files:
            return
        preview = _preview_and_show(ctx, ui, runner, session, files=files)
        if not preview.ok or not preview.pages:
            return
    elif scope == "选择目标页面":
        choices = [page["target"] for page in pages if page.get("target")]
        selected = ui.checkbox("选择目标页面", choices, checked=[])
        if not selected:
            return
        preview = _preview_and_show(ctx, ui, runner, session, targets=selected)
        if not preview.ok:
            return
        actual = {page["target"] for page in preview.pages}
        if actual - set(selected):
            ui.error(
                f"--targets 匹配到选择范围之外的页面：{sorted(actual - set(selected))[:5]}"
            )
            return
        targets = selected

    model = ui.text("模型（留空使用默认 sonnet）", default="")
    planned = [f"范围：{scope}"]
    if files:
        planned.append(f"--files {' '.join(files)}")
    if targets:
        planned.append(f"--targets {' '.join(targets)}")
    if model:
        planned.append(f"--model {model}")
    ui.panel("即将执行", "\n".join(planned))
    if not ui.confirm("确认调用 Claude 执行翻译并写回 docs/？", default=False):
        return

    ui.rule("执行翻译")
    result = actions.run_translate(
        ctx,
        runner,
        files=files,
        targets=targets,
        execute=True,
        model=model or None,
    )
    if result.returncode != 0:
        ui.error(f"翻译结束但存在失败页面（exit={result.returncode}）")
        remaining = actions.preview_translation(ctx, runner, files=files, targets=targets)
        session.preview = remaining
        show_preview(ui, remaining)
        return
    session.invalidate_preview()
    session.invalidate_gates()
    ui.success("翻译完成")
    if ui.confirm("是否运行质量门禁？", default=True):
        run_quality_flow(ctx, ui, runner, session)
