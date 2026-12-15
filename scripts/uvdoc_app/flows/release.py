"""发布版本（tag）交互流程。"""

from __future__ import annotations

import json
import time

from .. import actions, preflight
from ..commands import GH_WORKFLOW_CI, PR_BASE_BRANCH
from ..context import RepoContext
from ..preflight import Check
from ..process import Runner
from ..session import GateResult, Session
from ..status import collect_status, read_version
from ..ui import ConsoleUI
from .sync import gh_ready


def validate_version(value: str) -> bool | str:
    return True if preflight.SEMVER_RE.match(value) else "版本格式应形如 0.13.15（无 v 前缀）"


def _default_version(ctx: RepoContext, runner: Runner) -> str:
    snapshot = collect_status(ctx, runner)
    return snapshot.version or ""


def collect_release_checks(
    ctx: RepoContext,
    runner: Runner,
    session: Session,
    version: str,
) -> tuple[list[Check], str | None]:
    checks: list[Check] = []
    head = actions.git_rev_parse(ctx, runner, "HEAD")
    worktree = actions.git_worktree_state(ctx, runner)
    fetch = actions.git_fetch(ctx, runner, PR_BASE_BRANCH)
    target = None
    base_ref = f"origin/{PR_BASE_BRANCH}"
    if fetch.returncode != 0:
        checks.append(
            Check(
                "目标分支",
                preflight.BLOCK,
                f"git fetch {base_ref} 失败：{fetch.stderr.strip() or f'exit={fetch.returncode}'}",
                "请检查网络与 origin 权限后重试",
            )
        )
    else:
        target = actions.git_rev_parse(ctx, runner, base_ref)
        if target is None:
            checks.append(
                Check("目标分支", preflight.BLOCK, f"找不到 {base_ref}", "请检查远程分支")
            )
        elif head != target:
            checks.append(
                Check(
                    "目标提交",
                    preflight.BLOCK,
                    f"HEAD {(head or '')[:7]} 与 {base_ref} {target[:7]} 不一致",
                    f"请先切到 {PR_BASE_BRANCH} 并同步远程提交后再发布",
                )
            )
        else:
            checks.append(Check("目标提交", preflight.PASS, target[:7]))
    checks.append(
        preflight.check_clean_tree(None if worktree is None else not worktree)
    )
    checks.append(preflight.check_version(version))
    checks.append(preflight.check_site_version(version, read_version(ctx.root)))
    checks.append(
        preflight.check_tag_absent(
            version,
            local_exists=actions.git_tag_exists_local(ctx, runner, version),
            remote_exists=actions.git_tag_exists_remote(ctx, runner, version),
        )
    )

    try:
        upstream = json.loads((ctx.root / ".upstream/state.json").read_text(encoding="utf-8"))
        upstream_ref = upstream.get("ref")
    except (OSError, json.JSONDecodeError):
        upstream_ref = None
    if upstream_ref and upstream_ref != version:
        checks.append(
            Check("上游版本", preflight.WARN, f"站点版本 {version} 与上游 ref {upstream_ref} 不同")
        )

    if head:
        cache_allowed = worktree is True
        qa = session.gate(head, "qa") if cache_allowed else None
        if qa is None:
            report = actions.run_check(ctx, runner)
            ok = report.ok and not report.error
            session.record_gate(
                head, "qa", ok, f"errors={report.errors}", clean=cache_allowed
            )
            qa = GateResult(head, "qa", ok, f"errors={report.errors}")
        checks.append(
            Check("质量门禁", preflight.PASS if qa and qa.ok else preflight.BLOCK, qa.detail if qa else "")
        )

        build = session.gate(head, "build") if cache_allowed else None
        if build is None:
            result = actions.run_build(ctx, runner, capture=True)
            session.record_gate(
                head, "build", result.returncode == 0, f"exit={result.returncode}", clean=cache_allowed
            )
            build = GateResult(head, "build", result.returncode == 0, f"exit={result.returncode}")
        checks.append(
            Check("站点构建", preflight.PASS if build and build.ok else preflight.BLOCK, build.detail if build else "")
        )

        tests = session.gate(head, "tests") if cache_allowed else None
        if tests is None:
            result = actions.run_tests(ctx, runner, capture=True)
            session.record_gate(
                head, "tests", result.returncode == 0, f"exit={result.returncode}", clean=cache_allowed
            )
            tests = GateResult(head, "tests", result.returncode == 0, f"exit={result.returncode}")
        checks.append(
            Check("单元测试", preflight.PASS if tests and tests.ok else preflight.BLOCK, tests.detail if tests else "")
        )
    return checks, target


def locate_deploy_run(
    ctx: RepoContext,
    runner: Runner,
    tag: str,
    *,
    poll_attempts: int = 10,
    poll_interval: float = 2.0,
) -> dict | None:
    for attempt in range(poll_attempts):
        if poll_interval > 0 and attempt > 0:
            time.sleep(poll_interval)
        runs = actions.gh_run_list(ctx, runner, workflow=GH_WORKFLOW_CI, limit=15)
        if runs is None:
            continue
        for run in runs:
            if run.get("event") == "push" and run.get("headBranch") == tag:
                return run
    return None


def tag_and_push(
    ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session, version: str
) -> bool:
    checks, target = collect_release_checks(ctx, runner, session, version)
    ui.show_checks(checks)
    if preflight.has_failures(checks) or target is None:
        ui.error("发布检查未通过，已中止（未创建标签）")
        return False
    if ui.text(
        f"输入完整标签名 {version} 以确认发布",
        default="",
        validate=lambda value: True if value == version else f"请输入 {version}",
    ) != version:
        return False
    create = actions.git_create_tag(ctx, runner, version, target, f"uv 中文文档 {version}")
    if create.returncode != 0:
        ui.error(create.stderr.strip() or "创建标签失败")
        return False
    push = actions.git_push_tag(ctx, runner, version)
    if push.returncode != 0:
        ui.error(f"标签推送失败，本地标签保留：{push.stderr.strip()}")
        return False
    ui.success(f"已推送标签 {version}")
    if gh_ready(ctx, ui, runner):
        run = locate_deploy_run(ctx, runner, version)
        if run is None:
            ui.info("标签已推送，但暂未定位到部署运行，请到 Actions 页面查看")
            return True
        ui.success(f"部署运行 #{run.get('databaseId')}：{run.get('url', '')}")
        if ui.confirm("是否等待部署运行完成？", default=True):
            actions.gh_run_watch(ctx, runner, run.get("databaseId"))
    return True


def run_release_flow(ctx: RepoContext, ui: ConsoleUI, runner: Runner, session: Session) -> None:
    default_version = _default_version(ctx, runner)
    version = ui.text("发布版本", default=default_version, validate=validate_version)
    if not version:
        return
    tag_and_push(ctx, ui, runner, session, version)
