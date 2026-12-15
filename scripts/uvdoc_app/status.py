"""读取本地状态，生成仪表盘快照（只读）。"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .context import RepoContext
from .process import Runner, RunSpec

VERSION_RE = re.compile(r'<span class="version">v(\d+\.\d+\.\d+)</span>')


@dataclass
class StatusSnapshot:
    version: str | None = None
    upstream_ref: str | None = None
    local_base_commit: str | None = None
    translate_ref: str | None = None
    branch: str | None = None
    dirty: bool = False
    head: str | None = None
    recent_tags: list[str] = field(default_factory=list)
    sync_summary: dict = field(default_factory=dict)
    error: str | None = None

    @property
    def short_head(self) -> str:
        return (self.head or "")[:7]


def parse_mkdocs_version(text: str) -> str | None:
    match = VERSION_RE.search(text)
    return match.group(1) if match else None


def read_version(root: Path) -> str | None:
    try:
        return parse_mkdocs_version((root / "mkdocs.yml").read_text(encoding="utf-8"))
    except OSError:
        return None


def _read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _git(ctx: RepoContext, runner: Runner, *args: str) -> tuple[int, str, str]:
    result = runner.run(
        RunSpec(argv=["git", *args], cwd=ctx.root, capture=True)
    )
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def collect_status(ctx: RepoContext, runner: Runner) -> StatusSnapshot:
    snapshot = StatusSnapshot()
    snapshot.version = read_version(ctx.root)
    upstream = _read_json(ctx.root / ".upstream/state.json", {})
    snapshot.upstream_ref = upstream.get("ref")
    snapshot.local_base_commit = upstream.get("local_base_commit")
    translate_state = _read_json(ctx.root / ".translate/state.json", {})
    snapshot.translate_ref = translate_state.get("source_ref")
    report = _read_json(ctx.root / ".upstream/sync-report.json", {})
    snapshot.sync_summary = report.get("summary", {}) if isinstance(report, dict) else {}

    try:
        code, branch, _ = _git(ctx, runner, "rev-parse", "--abbrev-ref", "HEAD")
        if code == 0:
            snapshot.branch = branch or None
        code, status, error = _git(ctx, runner, "status", "--porcelain")
        if code == 0:
            snapshot.dirty = bool(status)
        else:
            snapshot.error = error or "无法读取工作区状态"
        code, head, _ = _git(ctx, runner, "rev-parse", "HEAD")
        if code == 0:
            snapshot.head = head or None
        code, tags, _ = _git(ctx, runner, "tag", "--sort=-v:refname")
        if code == 0:
            snapshot.recent_tags = [line for line in tags.splitlines() if line][:5]
    except (OSError, subprocess.SubprocessError) as exc:
        snapshot.error = str(exc)
    return snapshot


def format_summary(snapshot: StatusSnapshot) -> str:
    worktree = "未知" if snapshot.error else ("有改动" if snapshot.dirty else "干净")
    parts = [
        f"版本: v{snapshot.version or '?'}",
        f"上游: {snapshot.upstream_ref or '?'}",
        f"译文基线: {snapshot.translate_ref or '?'}",
        f"分支: {snapshot.branch or '?'}",
        f"工作区: {worktree}",
    ]
    if snapshot.recent_tags:
        parts.append(f"最近 tag: {snapshot.recent_tags[0]}")
    if snapshot.error:
        parts.append(f"状态错误: {snapshot.error}")
    return "  |  ".join(parts)
