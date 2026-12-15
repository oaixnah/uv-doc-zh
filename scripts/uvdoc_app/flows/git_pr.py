"""Git 与 PR 交互流程。"""

from __future__ import annotations

import re

from .. import actions
from ..commands import PR_BASE_BRANCH
from ..context import RepoContext
from ..process import Runner
from ..session import Session
from ..ui import ConsoleUI
from .sync import gh_ready

URL_RE = re.compile(r"https?://\S+")
PASS_CONCLUSIONS = {"SUCCESS", "NEUTRAL", "SKIPPED"}


def _status_paths(output: str) -> list[str]:
    paths: list[str] = []
    for line in output.splitlines():
        if len(line) < 4:
            continue
        raw = line[3:].strip()
        if " -> " in raw:
            raw = raw.split(" -> ", 1)[1]
        raw = raw.strip('"')
        if raw:
            paths.append(raw)
    return paths


def summarize_checks(view: dict) -> tuple[bool, str]:
    rollup = view.get("statusCheckRollup") or []
    if not rollup:
        return False, "没有检查项"
    pending = []
    failed = []
    for item in rollup:
        name = item.get("name") or item.get("context") or "check"
        status = str(item.get("status") or "").upper()
        conclusion = str(item.get("conclusion") or "").upper()
        state = str(item.get("state") or "").upper()
        if status:
            if status == "SUCCESS":
                continue
            if status != "COMPLETED":
                pending.append(name)
                continue
            if conclusion in PASS_CONCLUSIONS:
                continue
            failed.append(f"{name}({conclusion or status})")
            continue
        if state == "SUCCESS":
            continue
        if state in {"PENDING", "EXPECTED"}:
            pending.append(name)
            continue
        failed.append(f"{name}({state or 'unknown'})")
    if failed:
        return False, "失败：" + ", ".join(failed[:5])
    if pending:
        return False, "未完成：" + ", ".join(pending[:5])
    return True, f"{len(rollup)} 项检查全部通过"


def _current_branch(ctx: RepoContext, runner: Runner) -> str:
    return actions.git(ctx, runner, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()


def _create_branch(ctx: RepoContext, ui: ConsoleUI, runner: Runner) -> None:
    worktree = actions.git_worktree_state(ctx, runner)
    if worktree is None:
        ui.error("无法读取工作区状态，已中止创建分支")
        return
    if not worktree:
        ui.error("工作区不干净，请先提交或清理后再创建分支")
        return
    branch = ui.text("新分支名称", default="")
    if not branch or " " in branch:
        ui.error("分支名不能为空且不能包含空格")
        return
    if not ui.confirm(f"从 origin/{PR_BASE_BRANCH} 创建分支 {branch}？", default=True):
        return
    fetch = actions.git_fetch(ctx, runner, PR_BASE_BRANCH)
    if fetch.returncode != 0:
        ui.error(f"git fetch 失败：{fetch.stderr.strip()}")
        return
    result = actions.git_switch_new_branch(ctx, runner, branch, f"origin/{PR_BASE_BRANCH}")
    if result.returncode != 0:
        ui.error(result.stderr.strip() or "创建分支失败")
    else:
        ui.success(f"已切换到新分支 {branch}")


def _stage_and_commit(ctx: RepoContext, ui: ConsoleUI, runner: Runner) -> None:
    status = actions.git_status_short(ctx, runner)
    if not status.strip():
        ui.info("没有可提交的改动")
        return
    paths = _status_paths(status)
    ui.table("工作区改动", ["文件"], [[p] for p in paths])
    selected = ui.checkbox("选择要暂存的文件", paths, checked=paths)
    if not selected:
        return
    add = actions.git_add(ctx, runner, selected)
    if add.returncode != 0:
        ui.error(add.stderr.strip() or "git add 失败")
        return
    cached = actions.git(ctx, runner, "diff", "--cached", "--stat").stdout
    ui.panel("已暂存", cached.strip() or "(无)")
    message = ui.text("提交信息（Conventional Commits 风格）", default="")
    if not message:
        return
    if not ui.confirm("确认提交？", default=False):
        return
    result = actions.git_commit(ctx, runner, message)
    if result.returncode != 0:
        ui.error(result.stderr.strip() or "提交失败")
    else:
        ui.success("已提交")


def _push(ctx: RepoContext, ui: ConsoleUI, runner: Runner) -> None:
    branch = _current_branch(ctx, runner)
    if not branch or branch == "HEAD":
        ui.error("当前处于 detached HEAD，无法推送分支")
        return
    if not ui.confirm(f"推送当前分支 {branch} 到 origin？", default=False):
        return
    result = actions.git_push_branch(ctx, runner, branch)
    if result.returncode != 0:
        ui.error(result.stderr.strip() or "推送失败（不会自动 pull/rebase）")
    else:
        ui.success(f"已推送 {branch}")


def _create_pr(ctx: RepoContext, ui: ConsoleUI, runner: Runner) -> None:
    if not gh_ready(ctx, ui, runner):
        return
    branch = _current_branch(ctx, runner)
    existing = actions.gh_pr_list_open(ctx, runner, head=branch)
    if existing is None:
        ui.error("无法读取打开的 PR 列表，已中止以免重复创建")
        return
    if existing:
        ui.info(f"该分支已有打开的 PR：{existing[0].get('url')}")
        return
    title = ui.text("PR 标题", default="")
    if not title:
        return
    body = ui.text("PR 描述（单行，可留空）", default="")
    if not ui.confirm(
        f"创建草稿 PR：{branch} → {PR_BASE_BRANCH}？", default=True
    ):
        return
    result = actions.gh_pr_create(
        ctx, runner, head=branch, title=title, body=body, draft=True
    )
    if result.returncode != 0:
        ui.error(result.stderr.strip() or result.stdout.strip() or "创建 PR 失败")
        return
    match = URL_RE.search(result.stdout)
    ui.success(f"已创建草稿 PR：{match.group(0) if match else result.stdout.strip()}")


def _view_checks(ctx: RepoContext, ui: ConsoleUI, runner: Runner) -> None:
    if not gh_ready(ctx, ui, runner):
        return
    open_prs = actions.gh_pr_list_open(ctx, runner)
    if open_prs is None:
        ui.error("无法读取打开的 PR 列表")
        return
    if open_prs:
        rows = [(pr.get("number"), pr.get("title"), pr.get("headRefName")) for pr in open_prs]
        ui.table("打开的 PR", ["编号", "标题", "头分支"], rows)
    pr = ui.text("PR 编号", default=str(open_prs[0]["number"]) if open_prs else "")
    if not pr:
        return
    view = actions.gh_pr_view(ctx, runner, pr)
    if view is None:
        ui.error("无法读取 PR 信息")
        return
    ok, detail = summarize_checks(view)
    ui.panel(
        f"PR #{view.get('number')}",
        f"{view.get('title')}\n{view.get('headRefName')} → {view.get('baseRefName')}\n"
        f"检查：{detail}",
    )
    if ui.confirm("是否等待并查看检查进度？", default=False):
        actions.gh_pr_checks_live(ctx, runner, pr)


def _merge(ctx: RepoContext, ui: ConsoleUI, runner: Runner) -> None:
    if not gh_ready(ctx, ui, runner):
        return
    pr = ui.text("要合并的 PR 编号", default="")
    if not pr:
        return
    view = actions.gh_pr_view(ctx, runner, pr)
    if view is None:
        ui.error("无法读取 PR 信息")
        return
    ok, detail = summarize_checks(view)
    ui.panel(
        f"合并 PR #{view.get('number')}",
        f"{view.get('title')}\n{view.get('headRefName')} → {view.get('baseRefName')}\n"
        f"检查：{detail}",
    )
    if not ok:
        ui.error("检查未全部通过，禁止合并")
        return
    method = ui.select("合并方式", ["squash", "merge", "rebase"], default="squash")
    if not ui.confirm(f"确认以 {method} 方式合并 PR #{pr}？", default=False):
        return
    result = actions.gh_pr_merge(
        ctx,
        runner,
        pr,
        method=method,
        subject=f"{view.get('title')} (#{view.get('number')})",
    )
    if result.returncode != 0:
        ui.error(result.stderr.strip() or result.stdout.strip() or "合并失败")
    else:
        ui.success("已合并 PR")


def run_git_pr_flow(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    status = actions.git_status_short(ctx, runner)
    diff_stat = actions.git_diff_stat(ctx, runner)
    ui.panel(
        f"Git 状态（分支 {_current_branch(ctx, runner)}）",
        (status.strip() or "工作区干净") + ("\n\n" + diff_stat.strip() if diff_stat.strip() else ""),
    )
    choice = ui.select(
        "Git / PR 操作",
        [
            "创建分支",
            "暂存并提交",
            "推送当前分支",
            "创建草稿 PR",
            "查看 PR 检查",
            "合并 PR",
            "返回",
        ],
        default="返回",
    )
    if choice == "创建分支":
        _create_branch(ctx, ui, runner)
    elif choice == "暂存并提交":
        _stage_and_commit(ctx, ui, runner)
    elif choice == "推送当前分支":
        _push(ctx, ui, runner)
    elif choice == "创建草稿 PR":
        _create_pr(ctx, ui, runner)
    elif choice == "查看 PR 检查":
        _view_checks(ctx, ui, runner)
    elif choice == "合并 PR":
        _merge(ctx, ui, runner)
