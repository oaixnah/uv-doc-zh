#!/usr/bin/env python3
"""同步 astral-sh/uv 的英文文档到 source/。

用法：
    uv run scripts/sync_upstream.py --ref 0.13.15
    uv run scripts/sync_upstream.py --ref latest --dry-run
    uv run scripts/sync_upstream.py --ref 0.11.23 --check
    uv run scripts/sync_upstream.py --ref 0.13.15 --generated-dir .upstream/generated
    uv run scripts/sync_upstream.py --ref 0.13.15 --skip-generated
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

from lib.mapping import load_config
from lib.providers import (
    ProviderError,
    download_docs,
    expand_snippets,
    load_generated_dir,
    normalize_text,
    resolve_ref,
)
from lib.report import build_report
from lib.sections import parse_document, sha256_text
from lib.state import empty_upstream_state, load_json, save_json_atomic

VERSION_RE = re.compile(r"(<span class=\"version\">)v\d+\.\d+\.\d+(</span>)")
TAG_RE = re.compile(r"^\d+\.\d+\.\d+$")


def git_head() -> str | None:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True
    )
    return result.stdout.strip() if result.returncode == 0 else None


def read_source_dir(source_dir: Path) -> dict[str, str]:
    docs: dict[str, str] = {}
    if not source_dir.exists():
        return docs
    for path in sorted(source_dir.rglob("*.md")):
        rel = path.relative_to(source_dir).as_posix()
        docs[rel] = path.read_text(encoding="utf-8")
    return docs


def write_source_dir(source_dir: Path, docs: dict[str, str], *, prune: bool) -> list[str]:
    warnings: list[str] = []
    source_dir.mkdir(parents=True, exist_ok=True)
    for rel, text in docs.items():
        path = source_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(normalize_text(text), encoding="utf-8")
    if prune:
        for path in sorted(source_dir.rglob("*.md")):
            rel = path.relative_to(source_dir).as_posix()
            if rel not in docs:
                path.unlink()
                warnings.append(f"已删除 source/{rel}（上游不再提供）")
    return warnings


def state_entry(source_rel: str, text: str, config: dict) -> dict:
    doc = parse_document(text)
    kind = "generated" if source_rel in {
        config.get("splits", {}).get("cli", {}).get("source"),
        config.get("splits", {}).get("settings", {}).get("source"),
        config.get("splits", {}).get("environment", {}).get("source"),
        config.get("providers", {}).get("generated", {}).get("files", {}).get("preview"),
    } else "github"
    return {
        "provider": kind,
        "sha256": sha256_text(text),
        "sections": [
            {"key": section.key, "level": section.level, "semantic_hash": section.semantic_hash}
            for section in doc.sections
        ],
    }


def update_version(mkdocs_path: Path, tag: str) -> bool:
    if not mkdocs_path.exists() or not TAG_RE.match(tag):
        return False
    text = mkdocs_path.read_text(encoding="utf-8")
    new_text, count = VERSION_RE.subn(rf"\g<1>v{tag}\g<2>", text, count=1)
    if count == 0:
        return False
    mkdocs_path.write_text(new_text, encoding="utf-8")
    return True


def load_generated_files(
    config: dict, generated_dir: Path, *, skip: bool = False
) -> tuple[dict[str, str], list[str], bool]:
    """读取生成文件；返回 (文件, warning, 是否缺少部分或全部生成页)。"""
    files = config.get("providers", {}).get("generated", {}).get("files", {})
    expected = set(files.values())
    if skip:
        return {}, ["已跳过生成文件，保留现有生成页"], True
    generated, warnings = load_generated_dir(generated_dir, config)
    pending = not generated or not expected.issubset(generated)
    return generated, warnings, pending


def restore_pending_generated(
    new_docs: dict[str, str],
    old_docs: dict[str, str],
    generated_files: set[str],
    *,
    pending: bool,
) -> None:
    """生成文件不全时，仅回填缺失的旧生成页；已有新文件保持更新。"""
    if not pending:
        return
    for rel in generated_files:
        if rel not in new_docs and rel in old_docs:
            new_docs[rel] = old_docs[rel]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="latest", help="上游 tag/commit，默认 latest release")
    parser.add_argument("--repo", default=None, help="上游仓库，默认取 sync-map.yml")
    parser.add_argument("--config", default="sync-map.yml")
    parser.add_argument("--source-dir", default="source")
    parser.add_argument("--state", default=".upstream/state.json")
    parser.add_argument("--report", default=".upstream/sync-report.json")
    generated_source = parser.add_mutually_exclusive_group()
    generated_source.add_argument("--generated-dir", default=None, help="cargo 生成文件目录")
    generated_source.add_argument(
        "--skip-generated", action="store_true", help="跳过生成文件，保留现有生成页"
    )
    parser.add_argument("--dry-run", action="store_true", help="只输出报告，不落盘")
    parser.add_argument("--check", action="store_true", help="基线校验：有差异则非零退出")
    parser.add_argument("--allow-generated-pending", action="store_true")
    parser.add_argument("--prune", action="store_true", help="删除上游已移除的 source 文件")
    parser.add_argument("--no-version", action="store_true", help="不更新 mkdocs.yml 版本号")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    config = load_config(Path(args.config))
    repo = args.repo or config.get("providers", {}).get("github", {}).get("repo", "astral-sh/uv")
    source_dir = Path(args.source_dir)
    old_docs = read_source_dir(source_dir)
    warnings: list[str] = []

    try:
        resolved = resolve_ref(repo, args.ref)
        new_docs = download_docs(repo, resolved.fetch_ref)
    except (ProviderError, OSError, ValueError) as exc:
        print(f"错误：无法获取上游文档：{exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # requests 异常等
        print(f"错误：无法获取上游文档：{exc}", file=sys.stderr)
        return 2

    # 排除项：不写入 source/
    excluded = set(config.get("exclude", []))
    for rel in excluded:
        new_docs.pop(rel, None)

    generated_dir = Path(args.generated_dir) if args.generated_dir else Path(
        config.get("providers", {}).get("generated", {}).get("artifact_dir", ".upstream/generated")
    )
    generated, generated_warnings, generated_pending = load_generated_files(
        config, generated_dir, skip=args.skip_generated
    )
    warnings.extend(generated_warnings)
    if generated:
        new_docs.update(generated)

    snippet_warnings = expand_snippets(new_docs, generated, config)
    warnings.extend(snippet_warnings)

    generated_files = set(
        config.get("providers", {}).get("generated", {}).get("files", {}).values()
    )
    restore_pending_generated(
        new_docs, old_docs, generated_files, pending=generated_pending
    )

    report = build_report(
        old_docs,
        new_docs,
        config,
        ref=resolved.tag,
        commit=resolved.commit or resolved.tag,
        requested=args.ref,
        generated_pending=generated_pending,
    )
    report["warnings"].extend(warnings)

    summary = report["summary"]
    print(
        f"上游 {repo}@{resolved.tag} ({(resolved.commit or resolved.tag)[:12]}): "
        f"modified={summary['changed']} added={summary['added']} removed={summary['removed']} "
        f"unchanged={summary['unchanged']}"
    )
    for rel, info in report["files"].items():
        if info["status"] != "unchanged":
            detail = ""
            if info["sections"]:
                detail = " sections=" + ",".join(
                    f"{item['key']}:{item['status']}" for item in info["sections"][:6]
                )
            print(f"  [{info['status']}] {rel}{detail}")
    for warning in report["warnings"]:
        print(f"  ! {warning}")

    if args.dry_run:
        print("dry-run：未写入任何文件")
        return 0

    if args.check:
        unexpected = {
            rel: info
            for rel, info in report["files"].items()
            if info["status"] != "unchanged"
        }
        if generated_pending and args.allow_generated_pending:
            unexpected = {
                rel: info
                for rel, info in unexpected.items()
                if rel not in generated_files
            }
        if unexpected:
            print(f"基线校验失败：{len(unexpected)} 个文件与上游不一致", file=sys.stderr)
            return 1
        print("基线校验通过：source/ 与上游一致")
        return 0

    local_base_commit = git_head()
    warnings.extend(write_source_dir(source_dir, new_docs, prune=args.prune))

    state = load_json(Path(args.state), empty_upstream_state())
    state.update(
        {
            "ref": resolved.tag,
            "commit": resolved.commit,
            "local_base_commit": local_base_commit,
            "resolved_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "providers": {
                "github": {"kind": "tarball", "repo": repo},
                "generated": {
                    "kind": "cargo" if generated else "pending",
                    "artifact_dir": str(generated_dir),
                },
            },
            "files": {
                rel: state_entry(rel, text, config)
                for rel, text in sorted(new_docs.items())
            },
            "excluded": {rel: "excluded by sync-map.yml" for rel in sorted(excluded)},
            "source_only": sorted(config.get("source_only", [])),
            "warnings": warnings,
        }
    )
    save_json_atomic(Path(args.state), state)
    save_json_atomic(Path(args.report), report)

    if not args.no_version and update_version(Path("mkdocs.yml"), resolved.tag):
        print(f"已更新 mkdocs.yml 版本号: v{resolved.tag}")

    print(f"已写入 source/（{len(new_docs)} 个文件），状态: {args.state}，报告: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
