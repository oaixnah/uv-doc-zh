"""质量门禁、构建与测试。"""

from __future__ import annotations

from .. import actions
from ..commands import PR_BASE_BRANCH
from ..context import RepoContext
from ..process import Runner
from ..session import CheckReport, Session
from ..ui import ConsoleUI


def show_check_report(ui: ConsoleUI, report: CheckReport) -> None:
    if report.error and not report.issues:
        ui.error(report.error)
        if report.stderr:
            ui.print(report.stderr.strip())
        return
    ui.info(
        f"检查 {report.checked_pages} 页：error={report.errors} warning={report.warnings}"
    )
    if report.issues:
        rows = [
            (
                item.get("rule", ""),
                item.get("path", ""),
                item.get("section") or "",
                item.get("message", ""),
            )
            for item in report.issues
        ]
        ui.table("ERROR", ["规则", "路径", "章节", "说明"], rows)
    if report.warning_items:
        rows = [
            (
                item.get("rule", ""),
                item.get("path", ""),
                item.get("section") or "",
                item.get("message", ""),
            )
            for item in report.warning_items
        ]
        ui.table("WARNING", ["规则", "路径", "章节", "说明"], rows)


def run_build_gate(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> bool:
    ui.info("运行 mkdocs build --strict ...")
    result = actions.run_build(ctx, runner)
    ok = result.returncode == 0
    head = actions.git_rev_parse(ctx, runner, "HEAD") or ""
    clean = actions.git_worktree_state(ctx, runner) is True
    session.record_gate(head, "build", ok, f"exit={result.returncode}", clean=clean)
    if ok:
        ui.success("构建通过")
    else:
        ui.error(f"构建失败（exit={result.returncode}）")
    return ok


def run_test_gate(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> bool:
    ui.info("运行 pytest ...")
    result = actions.run_tests(ctx, runner)
    ok = result.returncode == 0
    head = actions.git_rev_parse(ctx, runner, "HEAD") or ""
    clean = actions.git_worktree_state(ctx, runner) is True
    session.record_gate(head, "tests", ok, f"exit={result.returncode}", clean=clean)
    if ok:
        ui.success("测试通过")
    else:
        ui.error(f"测试失败（exit={result.returncode}）")
    return ok


def run_quality_flow(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    base_ref = f"origin/{PR_BASE_BRANCH}"
    scope = ui.select(
        "检查范围",
        [f"仅检查变更页（{base_ref}）", "全量检查", "返回"],
        default=f"仅检查变更页（{base_ref}）",
    )
    if scope == "返回":
        return
    changed_from = base_ref if scope.startswith("仅检查") else None
    if changed_from and actions.git_rev_parse(ctx, runner, changed_from) is None:
        ui.error(
            f"找不到 {base_ref}；请先 git fetch origin {PR_BASE_BRANCH}，或明确选择全量检查"
        )
        return
    report = actions.run_check(ctx, runner, changed_from=changed_from)
    show_check_report(ui, report)
    head = actions.git_rev_parse(ctx, runner, "HEAD") or ""
    scope_name = "full" if changed_from is None else "changed"
    clean = actions.git_worktree_state(ctx, runner) is True
    session.record_gate(
        head, "qa", report.ok, f"errors={report.errors}", scope=scope_name, clean=clean
    )

    if report.error and not report.issues:
        return
    choice = ui.select(
        "下一步",
        ["运行构建", "运行测试", "运行构建 + 测试", "返回"],
        default="返回",
    )
    if choice in {"运行构建", "运行构建 + 测试"}:
        run_build_gate(ctx, ui, runner, session)
    if choice in {"运行测试", "运行构建 + 测试"}:
        run_test_gate(ctx, ui, runner, session)
