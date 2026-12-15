"""uvdoc 命令行入口：子命令与交互式菜单。"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

from . import actions
from .commands import PR_BASE_BRANCH, check_argv, push_argv, sync_argv, translate_argv
from .context import RepoContext
from .flows import dashboard, git_pr, quality, release, search_push, sync, translate, workflows
from .process import Runner, SubprocessRunner
from .session import Session
from .status import collect_status, format_summary
from .ui import Cancelled, ConsoleUI

MENU = [
    "状态与报告",
    "同步上游文档",
    "翻译待处理内容",
    "质量门禁与构建",
    "Git 与 PR",
    "发布版本（tag）",
    "搜索引擎推送",
    "GitHub Actions",
    "帮助",
    "退出",
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uvdoc",
        description="uv-doc-zh 维护 CLI：无参数进入交互菜单，或使用子命令执行单个动作。",
    )
    sub = parser.add_subparsers(dest="command")

    status_parser = sub.add_parser("status", help="显示仓库状态与待翻译统计")
    status_parser.add_argument("--json", action="store_true", help="输出 JSON")

    sync_parser = sub.add_parser("sync", help="同步上游英文文档（等价 sync_upstream.py）")
    sync_parser.add_argument("--ref", default="latest")
    sync_source = sync_parser.add_mutually_exclusive_group()
    sync_source.add_argument("--generated-dir", default=None)
    sync_source.add_argument(
        "--skip-generated", action="store_true", help="跳过生成文件，保留现有生成页"
    )
    sync_parser.add_argument("--dry-run", action="store_true")
    sync_parser.add_argument("--check", action="store_true")
    sync_parser.add_argument("--allow-generated-pending", action="store_true")
    sync_parser.add_argument("--prune", action="store_true")
    sync_parser.add_argument("--no-version", action="store_true")

    translate_parser = sub.add_parser("translate", help="增量翻译（等价 translate.py）")
    translate_parser.add_argument("--files", nargs="*", default=None)
    translate_parser.add_argument("--targets", nargs="*", default=None)
    translate_mode = translate_parser.add_mutually_exclusive_group()
    translate_mode.add_argument("--dry-run", action="store_true")
    translate_mode.add_argument("--execute", action="store_true")
    translate_parser.add_argument("--mock", action="store_true")
    translate_parser.add_argument("--allow-drift", action="store_true")
    translate_parser.add_argument("--model", default=None)
    translate_parser.add_argument("--max-budget-usd", type=float, default=None)
    translate_parser.add_argument("--base-ref", default=None)

    check_parser = sub.add_parser("check", help="译文质量门禁（等价 check_translation.py）")
    check_parser.add_argument("--changed-from", default=None)
    check_parser.add_argument("--build", action="store_true")
    check_parser.add_argument("--strict-links", action="store_true")
    check_parser.add_argument("--json", default=None, help="QA JSON 报告输出路径")

    sub.add_parser("build", help="运行 mkdocs build --strict")
    sub.add_parser("test", help="运行 pytest")

    pr_parser = sub.add_parser("pr", help="PR 操作")
    pr_action = pr_parser.add_mutually_exclusive_group()
    pr_action.add_argument("--list", action="store_true")
    pr_action.add_argument("--create", action="store_true")
    pr_action.add_argument("--checks", default=None, metavar="PR")
    pr_action.add_argument("--merge", default=None, metavar="PR")
    pr_parser.add_argument("--head", default=None)
    pr_parser.add_argument("--base", default=PR_BASE_BRANCH)
    pr_parser.add_argument("--title", default=None)
    pr_parser.add_argument("--body", default="")
    pr_parser.add_argument("--no-draft", action="store_true")
    pr_parser.add_argument("--method", default="squash", choices=["squash", "merge", "rebase"])

    release_parser = sub.add_parser("release", help="发布检查并可打 tag 推送")
    release_parser.add_argument("version")
    release_parser.add_argument("--check-only", action="store_true")

    push_parser = sub.add_parser(
        "search-push", help="人工推送 sitemap URL 到 Bing/Google（等价 push_changed_urls.py）"
    )
    push_scope = push_parser.add_mutually_exclusive_group()
    push_scope.add_argument("--since", default=None)
    push_scope.add_argument("--all", action="store_true")
    push_parser.add_argument("--dry-run", action="store_true")
    push_parser.add_argument("--max-google", type=int, default=None)
    push_parser.add_argument("--strict", action="store_true")

    workflow_parser = sub.add_parser("workflow", help="GitHub Actions 列表/触发/等待")
    workflow_parser.add_argument("action", choices=["list", "run", "watch", "logs"])
    workflow_parser.add_argument("run_id", nargs="?", default=None)
    workflow_parser.add_argument("--workflow", default="sync-upstream.yml")
    workflow_parser.add_argument("--branch", default="main")
    workflow_parser.add_argument("--upstream-ref", default="")
    workflow_parser.add_argument("--translate", action="store_true")
    workflow_parser.add_argument("--dry-run", action="store_true")
    workflow_parser.add_argument("--limit", type=int, default=15)
    return parser


def _interactive(ctx: RepoContext, runner: Runner, ui: ConsoleUI, session: Session) -> int:
    handlers = {
        "状态与报告": dashboard.run_dashboard,
        "同步上游文档": sync.run_sync_flow,
        "翻译待处理内容": translate.run_translate_flow,
        "质量门禁与构建": quality.run_quality_flow,
        "Git 与 PR": git_pr.run_git_pr_flow,
        "发布版本（tag）": release.run_release_flow,
        "搜索引擎推送": search_push.run_search_push_flow,
        "GitHub Actions": workflows.run_workflows_flow,
    }
    try:
        while True:
            dashboard.render_dashboard(ui, ctx, runner, session)
            choice = ui.select("选择操作", MENU, default="状态与报告")
            if choice == "退出":
                return 0
            if choice == "帮助":
                ui.panel(
                    "帮助",
                    f"完整流程与参数说明见 {ctx.root / 'AUTOMATION.md'}\n"
                    "各底层脚本支持 --help；本 CLI 的菜单只封装常用安全流程。",
                )
            else:
                try:
                    handlers[choice](ctx, ui, runner, session)
                except Cancelled:
                    ui.info("已取消")
            try:
                ui.pause()
            except Cancelled:
                return 0
    except (Cancelled, KeyboardInterrupt):
        ui.info("已退出")
        return 0


def _cmd_status(ctx, runner, ui, as_json: bool) -> int:
    snapshot = collect_status(ctx, runner)
    preview = actions.preview_translation(ctx, runner)
    if as_json:
        payload = {
            "snapshot": dataclasses.asdict(snapshot),
            "pending": dataclasses.asdict(preview),
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    print(format_summary(snapshot))
    if preview.error:
        print(f"待翻译：无法获取（{preview.error}）")
    else:
        stats = preview.stats
        print(
            f"待翻译：{stats.get('pages', 0)} 页 / {stats.get('sections', 0)} 节 / "
            f"约 {stats.get('chars', 0)} 字符"
        )
    return 0


def _cmd_pr(ctx, runner, ui, args) -> int:
    if args.list or not (args.create or args.checks or args.merge):
        data = actions.gh_pr_list_open(ctx, runner, head=args.head)
        if data is None:
            ui.error("无法读取打开的 PR 列表")
            return 1
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    if args.create:
        head = args.head or actions.git(ctx, runner, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        if not args.title:
            ui.error("创建 PR 需要 --title")
            return 2
        result = actions.gh_pr_create(
            ctx,
            runner,
            head=head,
            title=args.title,
            body=args.body,
            base=args.base,
            draft=not args.no_draft,
        )
        if result.stdout:
            print(result.stdout.strip())
        if result.stderr:
            print(result.stderr.strip(), file=sys.stderr)
        return result.returncode
    if args.checks:
        view = actions.gh_pr_view(ctx, runner, args.checks)
        if view is None:
            ui.error("无法读取 PR 信息")
            return 1
        ok, detail = git_pr.summarize_checks(view)
        print(json.dumps({"ok": ok, "detail": detail, "pr": view.get("number")}, ensure_ascii=False))
        return 0 if ok else 1
    if args.merge:
        view = actions.gh_pr_view(ctx, runner, args.merge)
        if view is None:
            ui.error("无法读取 PR 信息")
            return 1
        ok, detail = git_pr.summarize_checks(view)
        if not ok:
            ui.error(f"检查未全部通过：{detail}")
            return 1
        result = actions.gh_pr_merge(
            ctx,
            runner,
            args.merge,
            method=args.method,
            subject=f"{view.get('title')} (#{view.get('number')})",
        )
        if result.stdout:
            print(result.stdout.strip())
        if result.stderr:
            print(result.stderr.strip(), file=sys.stderr)
        return result.returncode
    return 0


def _cmd_release(ctx, runner, ui, session, args) -> int:
    checks, target = release.collect_release_checks(ctx, runner, session, args.version)
    ui.show_checks(checks)
    failed = [item for item in checks if item.blocking]
    if failed or target is None:
        return 1
    if args.check_only:
        return 0
    create = actions.git_create_tag(
        ctx, runner, args.version, target, f"uv 中文文档 {args.version}"
    )
    if create.returncode != 0:
        ui.error(create.stderr.strip() or "创建标签失败")
        return create.returncode
    push = actions.git_push_tag(ctx, runner, args.version)
    if push.returncode != 0:
        ui.error(push.stderr.strip() or "推送标签失败")
        return push.returncode
    ui.success(f"已推送标签 {args.version}")
    return 0


def _cmd_workflow(ctx, runner, ui, args) -> int:
    if args.action == "list":
        data = actions.gh_run_list(
            ctx, runner, workflow=args.workflow, limit=args.limit
        )
        if data is None:
            ui.error("无法读取工作流运行列表")
            return 1
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    if args.action == "run":
        result = actions.gh_workflow_run(
            ctx,
            runner,
            args.workflow,
            args.branch,
            {
                "ref": args.upstream_ref,
                "translate": "true" if args.translate else "false",
                "dry_run": "true" if args.dry_run else "false",
            },
        )
        if result.returncode != 0:
            ui.error(result.stderr.strip() or "触发失败")
        else:
            ui.success("已触发工作流")
        return result.returncode
    if not args.run_id:
        ui.error("需要运行 ID")
        return 2
    if args.action == "watch":
        return actions.gh_run_watch(ctx, runner, args.run_id).returncode
    return actions.gh_run_log_failed(ctx, runner, args.run_id).returncode


def run(
    argv: list[str] | None = None,
    *,
    ctx: RepoContext | None = None,
    runner: Runner | None = None,
    ui: ConsoleUI | None = None,
    session: Session | None = None,
    stdin_isatty: bool | None = None,
) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    ctx = ctx or RepoContext.discover()
    runner = runner or SubprocessRunner()
    ui = ui or ConsoleUI()
    session = session or Session()

    command = args.command
    if command is None:
        is_tty = sys.stdin.isatty() if stdin_isatty is None else stdin_isatty
        if not is_tty:
            parser.print_help()
            print("\n非交互终端：请使用子命令，或运行 uv run scripts/uvdoc.py --help")
            return 2
        return _interactive(ctx, runner, ui, session)

    if command == "status":
        return _cmd_status(ctx, runner, ui, args.json)
    if command == "sync":
        generated_dir = (
            ctx.resolve_path(args.generated_dir) if args.generated_dir else None
        )
        argv_list = sync_argv(
            ctx,
            ref=args.ref,
            generated_dir=generated_dir,
            dry_run=args.dry_run,
            check=args.check,
            prune=args.prune,
            no_version=args.no_version,
            allow_generated_pending=args.allow_generated_pending,
            skip_generated=args.skip_generated,
        )
        return actions.run(ctx, runner, argv_list).returncode
    if command == "translate":
        argv_list = translate_argv(
            ctx,
            files=args.files,
            targets=args.targets,
            execute=args.execute,
            dry_run=args.dry_run,
            mock=args.mock,
            allow_drift=args.allow_drift,
            model=args.model,
            max_budget_usd=args.max_budget_usd,
            base_ref=args.base_ref,
        )
        return actions.run(ctx, runner, argv_list).returncode
    if command == "check":
        json_path = ctx.resolve_path(args.json) if args.json else None
        argv_list = check_argv(
            ctx,
            changed_from=args.changed_from,
            build=args.build,
            strict_links=args.strict_links,
            json_path=json_path,
        )
        return actions.run(ctx, runner, argv_list).returncode
    if command == "build":
        return actions.run_build(ctx, runner).returncode
    if command == "test":
        return actions.run_tests(ctx, runner).returncode
    if command == "search-push":
        argv_list = push_argv(
            ctx,
            since=args.since,
            all_=args.all,
            dry_run=args.dry_run,
            max_google=args.max_google,
            strict=args.strict,
        )
        return actions.run(ctx, runner, argv_list).returncode
    if command == "pr":
        return _cmd_pr(ctx, runner, ui, args)
    if command == "release":
        return _cmd_release(ctx, runner, ui, session, args)
    if command == "workflow":
        return _cmd_workflow(ctx, runner, ui, args)
    return 0


def main(argv: list[str] | None = None) -> int:
    return run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
