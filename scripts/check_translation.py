#!/usr/bin/env python3
"""译文质量门禁。

检查项：
- 章节覆盖与标题层级；
- 代码块结构与非注释行一致；
- CLI reference HTML 的条目/锚点/选项名一致；
- 相对链接目标存在；
- 漏译段落；
- front matter 基本约束；
- 可选：mkdocs build --strict。
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import posixpath
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from lib.mapping import (
    LinkContext,
    PagePlan,
    align_plan,
    build_link_context,
    front_matter_keys,
    load_config,
    plans_for_source,
    rewrite_links,
)
from lib.sections import (
    Block,
    Document,
    Section,
    count_english_words,
    has_cjk,
    parse_cli_dl,
    parse_document,
)

MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_URL_RE = re.compile(r'(?:href|src)="([^"]+)"')
CLI_LABEL_RE = re.compile(r'<h3 class="cli-reference">(.*?)</h3>')
COMMENT_PREFIXES = ("#", "//", "--", ";", "<!--", "/*", "*")
ALLOWED_CLI_LABELS = {"用法", "参数", "选项", "命令"}
SHELL_LANGS = {"console", "bash", "sh", "shell", "zsh", "fish", "powershell", "ps1", "cmd"}
PROMPT_RE = re.compile(r"^\s*(?:\$|>|%|PS>)\s?")
TRAILING_COMMENT_RE = re.compile(r"\s+#.*$")
SOURCE_ONLY_LINK_PARTS = ("internals/index.md", "policies/index.md", "troubleshooting/index.md")
FENCE_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})")


def normalize_code_line(line: str) -> str:
    line = line.replace("\xa0", " ").rstrip()
    line = PROMPT_RE.sub("", line)
    line = TRAILING_COMMENT_RE.sub("", line)
    return line.rstrip()


def is_comment(line: str) -> bool:
    stripped = PROMPT_RE.sub("", line).strip()
    return stripped.startswith(COMMENT_PREFIXES)


def prose_only(block: Block) -> str:
    """去掉 fenced code、tab/admonition 标记、列表链接等，只留自然语言。"""
    lines: list[str] = []
    in_fence = False
    for line in block.raw.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        stripped = line.strip()
        if stripped.startswith(("===", "!!!", "???", "<", "|")):
            continue
        lines.append(line)
    text = "\n".join(lines)
    from lib.sections import strip_inline

    return strip_inline(text).strip()


@dataclass
class Issue:
    level: str  # error | warning
    rule: str
    path: str
    message: str
    section: str | None = None

    def as_dict(self) -> dict:
        return {
            "level": self.level,
            "rule": self.rule,
            "path": self.path,
            "section": self.section,
            "message": self.message,
        }


@dataclass
class CheckContext:
    root: Path
    docs_dir: Path
    config: dict
    allowlist: list[dict]
    link_context: LinkContext
    strict_links: bool = False
    issues: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    checked_pages: int = 0

    def error(self, rule: str, path: str, message: str, section: str | None = None) -> None:
        issue = Issue("error", rule, path, message, section)
        if self._allowed(issue):
            self.warnings.append(issue)
        else:
            self.issues.append(issue)

    def warn(self, rule: str, path: str, message: str, section: str | None = None) -> None:
        self.warnings.append(Issue("warning", rule, path, message, section))

    def _allowed(self, issue: Issue) -> bool:
        for entry in self.allowlist:
            if entry.get("rule") != issue.rule:
                continue
            if entry.get("path") and not fnmatch.fnmatch(issue.path, entry["path"]):
                continue
            match = entry.get("match")
            if match and match not in issue.message:
                continue
            expires = entry.get("expires")
            if expires:
                try:
                    if dt.date.fromisoformat(str(expires)) < dt.date.today():
                        continue
                except ValueError:
                    pass
            return True
        return False


def load_allowlist(path: Path) -> list[dict]:
    if not path.exists():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if isinstance(data, dict):
        data = data.get("entries", [])
    if not isinstance(data, list):
        raise SystemExit("translation-allowlist.yml 格式错误：应为列表")
    if len(data) > 50:
        raise SystemExit("allowlist 条目超过 50 条，请先修复问题而不是继续加白名单")
    return data


def code_payload(block: Block) -> list[str]:
    lines = block.raw.splitlines()
    if not lines:
        return []
    return lines[1:-1] if len(lines) >= 2 else []


def check_code_blocks(ctx: CheckContext, path: str, source: Section, target: Section) -> None:
    source_blocks = [b for b in source.blocks() if b.kind == "code"]
    target_blocks = [b for b in target.blocks() if b.kind == "code"]
    if len(source_blocks) != len(target_blocks):
        ctx.error(
            "code-block-count",
            path,
            f"代码块数量不一致：source={len(source_blocks)} target={len(target_blocks)}",
            source.key,
        )
        return
    for index, (source_block, target_block) in enumerate(zip(source_blocks, target_blocks), 1):
        source_lines = code_payload(source_block)
        target_lines = code_payload(target_block)
        source_info = source_block.raw.splitlines()[0].strip()
        target_info = target_block.raw.splitlines()[0].strip()
        source_lang = source_info.lstrip("`~").split()[0] if source_info.lstrip("`~").split() else ""
        target_lang = target_info.lstrip("`~").split()[0] if target_info.lstrip("`~").split() else ""
        if source_info != target_info and not (
            source_lang in SHELL_LANGS and target_lang in SHELL_LANGS
        ):
            ctx.error(
                "code-fence",
                path,
                f"第 {index} 个代码块 fence 不一致：{source_info!r} != {target_info!r}",
                source.key,
            )
        source_noncomment = [
            normalize_code_line(line) for line in source_lines if not is_comment(line)
        ]
        target_noncomment = [
            normalize_code_line(line) for line in target_lines if not is_comment(line)
        ]
        if len(source_noncomment) != len(target_noncomment):
            ctx.error(
                "code-content",
                path,
                f"第 {index} 个代码块非注释行数量不一致："
                f"{len(source_noncomment)} != {len(target_noncomment)}",
                source.key,
            )
            continue
        for line_no, (left, right) in enumerate(zip(source_noncomment, target_noncomment), 1):
            if left == right:
                continue
            # 源行里的 <占位符> 允许在译文中被翻译
            if "<" in left and ">" in left and has_cjk(right):
                continue
            ctx.error(
                "code-content",
                path,
                f"第 {index} 个代码块非注释行不一致（第 {line_no} 行）：{left!r} != {right!r}",
                source.key,
            )
            break


def check_cli_html(ctx: CheckContext, path: str, source: Section, target: Section) -> None:
    source_blocks = [b for b in source.blocks() if b.kind in {"cli-dl", "cli-heading"}]
    target_blocks = [b for b in target.blocks() if b.kind in {"cli-dl", "cli-heading"}]
    source_labels = [label for b in source_blocks for label in CLI_LABEL_RE.findall(b.raw)]
    target_labels = [label for b in target_blocks for label in CLI_LABEL_RE.findall(b.raw)]
    for label in target_labels:
        if label not in ALLOWED_CLI_LABELS:
            ctx.error("cli-label", path, f"CLI 标题未统一为中文：{label!r}", source.key)
    if len(source_labels) != len(target_labels):
        ctx.error(
            "cli-heading-count",
            path,
            f"CLI 标题数量不一致：source={len(source_labels)} target={len(target_labels)}",
            source.key,
        )

    source_entries = [entry for b in source_blocks if b.kind == "cli-dl" for entry in parse_cli_dl(b.raw)]
    target_entries = [entry for b in target_blocks if b.kind == "cli-dl" for entry in parse_cli_dl(b.raw)]
    if len(source_entries) != len(target_entries):
        ctx.error(
            "cli-entry-count",
            path,
            f"CLI 条目数量不一致：source={len(source_entries)} target={len(target_entries)}",
            source.key,
        )
        return
    for source_entry, target_entry in zip(source_entries, target_entries):
        if source_entry.entry_id != target_entry.entry_id:
            ctx.error(
                "cli-entry-id",
                path,
                f"CLI 条目 id 不一致：{source_entry.entry_id!r} != {target_entry.entry_id!r}",
                source.key,
            )
            continue
        if source_entry.code_texts != target_entry.code_texts:
            ctx.error(
                "cli-entry-name",
                path,
                f"CLI 条目 {source_entry.entry_id} 的选项名不一致",
                source.key,
            )
        if source_entry.href != target_entry.href:
            ctx.error(
                "cli-entry-href",
                path,
                f"CLI 条目 {source_entry.entry_id} 的锚点不一致："
                f"{source_entry.href!r} != {target_entry.href!r}",
                source.key,
            )


def extract_links(text: str) -> set[str]:
    links = set(MD_LINK_RE.findall(text))
    links.update(HTML_URL_RE.findall(text))
    return links


def check_links(
    ctx: CheckContext,
    path: str,
    target_rel: str,
    source: Section,
    target: Section,
) -> None:
    def usable(link: str) -> bool:
        if link.startswith(("<", "http://", "https://", "mailto:", "#")):
            return False
        if "://" in link or "::" in link or link.startswith(("Self:", "crate:")):
            return False
        if any(part in link for part in SOURCE_ONLY_LINK_PARTS):
            return False
        return True

    def normalized(link: str) -> str:
        path, _, fragment = link.partition("#")
        path = posixpath.normpath(path.lstrip("./"))
        return f"{path}#{fragment}" if fragment else path

    rewritten_source = rewrite_links(source.raw, target_rel, ctx.link_context)
    source_links = {link for link in extract_links(rewritten_source) if usable(link)}
    target_links = {link for link in extract_links(target.raw) if usable(link)}
    target_normalized = {normalized(link) for link in target_links}
    missing: set[str] = set()
    for link in source_links:
        if not (link.endswith(".md") or ".md#" in link):
            continue
        if normalized(link) in target_normalized:
            continue
        bare = normalized(link).split("#", 1)[0]
        if "#" not in link and any(
            target_link.split("#", 1)[0] == bare for target_link in target_normalized
        ):
            continue
        missing.add(link)
    if missing:
        message = f"译文缺少链接：{sorted(missing)[:5]}"
        if ctx.strict_links:
            ctx.error("link-missing", path, message, source.key)
        else:
            ctx.warn("link-missing", path, message, source.key)

    target_dir = posixpath.dirname(posixpath.join(ctx.docs_dir.as_posix(), target_rel))
    for link in target_links:
        if link.startswith(("../../assets/", "assets/")):
            continue
        bare = link.split("#", 1)[0]
        if not bare or bare.startswith("//") or bare.endswith("/"):
            continue
        if not ("/" in bare or bare.endswith(".md")):
            continue
        resolved = posixpath.normpath(posixpath.join(target_dir, bare))
        if not Path(resolved).exists():
            ctx.error("link-target", path, f"链接目标不存在：{link}", source.key)


def check_untranslated(
    ctx: CheckContext,
    path: str,
    target: Document,
    *,
    start_line: int | None = None,
) -> None:
    for section in target.sections:
        for block in section.blocks():
            if block.kind not in {"paragraph", "admonition", "blockquote"}:
                continue
            lines = [line.strip() for line in block.raw.splitlines() if line.strip()]
            if all(
                not line
                or line.startswith(("- [", "* [", "1. ["))
                or re.match(r"^\[[^\]]+\]:", line)
                or re.match(r"^https?://", line)
                for line in lines
            ):
                continue
            text = prose_only(block)
            if not text or has_cjk(text):
                continue
            if count_english_words(text) > 8 and len(text) > 50:
                snippet = re.sub(r"\s+", " ", text)[:120]
                ctx.error(
                    "untranslated",
                    path,
                    f"疑似未翻译段落：{snippet!r}",
                    section.key,
                )


def check_front_matter(
    ctx: CheckContext,
    path: str,
    target_rel: str,
    target: Document,
    raw: str,
) -> None:
    if not target.front_matter_raw:
        ctx.warn("front-matter-missing", path, "文件没有 front matter")
        return
    lines = target.front_matter_raw.splitlines()
    body = "\n".join(lines[1:-1]) if len(lines) >= 2 else ""
    try:
        data = yaml.safe_load(body) or {}
    except yaml.YAMLError as exc:
        ctx.error("front-matter-yaml", path, f"front matter YAML 非法：{exc}")
        return
    if not isinstance(data, dict):
        ctx.error("front-matter-yaml", path, "front matter 不是映射")
        return
    required = front_matter_keys(ctx.config, target_rel)
    for key in required:
        if key not in data:
            ctx.error("front-matter-key", path, f"缺少 front matter 字段：{key}")
    description = data.get("description")
    if isinstance(description, str):
        if not has_cjk(description):
            ctx.error("front-matter-description", path, "description 不含中文")
        if len(description) > 400:
            ctx.error(
                "front-matter-description",
                path,
                f"description 过长：{len(description)}",
            )
        elif len(description) < 15:
            ctx.warn(
                "front-matter-description",
                path,
                f"description 偏短：{len(description)}",
            )
    elif "description" in data:
        ctx.error("front-matter-description", path, "description 不是字符串")


def check_plan(
    ctx: CheckContext,
    plan: PagePlan,
    target_text: str,
    state_entries: list[dict] | None = None,
) -> None:
    target_rel = plan.target_rel
    path = posixpath.join(ctx.docs_dir.as_posix(), target_rel)
    target_doc = parse_document(target_text)
    pairs = align_plan(plan, target_doc, state_entries)
    ctx.checked_pages += 1

    missing = [pair.source.key for pair in pairs if pair.target is None]
    if missing:
        ctx.error(
            "section-missing",
            path,
            f"目标页缺少 {len(missing)} 个章节：{missing[:5]}",
        )
    for pair in pairs:
        if pair.target is None:
            continue
        check_code_blocks(ctx, path, pair.source, pair.target)
        check_cli_html(ctx, path, pair.source, pair.target)
        check_links(ctx, path, target_rel, pair.source, pair.target)
    check_untranslated(ctx, path, target_doc)
    check_front_matter(ctx, path, target_rel, target_doc, target_text)


def changed_targets(changed_from: str, docs_dir: Path) -> set[str]:
    tracked = subprocess.run(
        ["git", "diff", "--name-only", changed_from, "--", docs_dir.as_posix()],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--", docs_dir.as_posix()],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return {
        line.strip().removeprefix(docs_dir.as_posix() + "/")
        for line in (tracked + untracked).splitlines()
        if line.strip().endswith(".md")
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="sync-map.yml")
    parser.add_argument("--source-dir", default="source")
    parser.add_argument("--docs-dir", default="docs")
    parser.add_argument("--allowlist", default="translation-allowlist.yml")
    parser.add_argument("--state", default=".translate/state.json")
    parser.add_argument("--changed-from", default=None, help="只检查该 git ref 以来变化的页面")
    parser.add_argument("--build", action="store_true", help="额外执行 mkdocs build --strict")
    parser.add_argument("--strict-links", action="store_true", help="链接集合不一致视为 error")
    parser.add_argument("--json", default=None, help="输出 JSON 报告路径")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    config = load_config(Path(args.config))
    source_dir = Path(args.source_dir)
    docs_dir = Path(args.docs_dir)
    if not source_dir.exists() or not docs_dir.exists():
        print("source/ 或 docs/ 不存在", file=sys.stderr)
        return 2

    cli_doc = parse_document((source_dir / "reference/cli.md").read_text(encoding="utf-8")) if (source_dir / "reference/cli.md").exists() else None
    settings_doc = parse_document((source_dir / "reference/settings.md").read_text(encoding="utf-8")) if (source_dir / "reference/settings.md").exists() else None
    link_context = build_link_context(cli_doc, settings_doc, config)

    translate_state = {}
    state_path = Path(args.state)
    if state_path.exists():
        translate_state = json.loads(state_path.read_text(encoding="utf-8"))

    ctx = CheckContext(
        root=Path.cwd(),
        docs_dir=docs_dir,
        config=config,
        allowlist=load_allowlist(Path(args.allowlist)),
        link_context=link_context,
        strict_links=args.strict_links,
    )

    changed = changed_targets(args.changed_from, docs_dir) if args.changed_from else None
    for source_path in sorted(source_dir.rglob("*.md")):
        source_rel = source_path.relative_to(source_dir).as_posix()
        source_doc = parse_document(source_path.read_text(encoding="utf-8"))
        for plan in plans_for_source(source_rel, source_doc, config):
            if plan.kind in {"manual", "source_only"} or not plan.target_rel:
                continue
            if changed is not None and plan.target_rel not in changed:
                continue
            target_path = docs_dir / plan.target_rel
            if not target_path.exists():
                ctx.error("page-missing", posixpath.join(docs_dir.as_posix(), plan.target_rel), "译文页不存在")
                continue
            state_entries = (
                translate_state.get("pages", {})
                .get(plan.target_rel, {})
                .get("sections")
            )
            check_plan(
                ctx,
                plan,
                target_path.read_text(encoding="utf-8"),
                state_entries,
            )

    if args.build:
        env = os.environ.copy()
        env.update(
            {
                "UV_ANALYTICS_PROVIDER": "",
                "UV_GOOGLE_ANALYTICS_KEY": "",
                "UV_CLARITY_PROJECT_ID": "",
            }
        )
        result = subprocess.run(
            [sys.executable, "-m", "mkdocs", "build", "--strict"],
            env=env,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            ctx.error("mkdocs-build", "mkdocs.yml", result.stderr.strip()[-2000:])

    report = {
        "checked_pages": ctx.checked_pages,
        "errors": len(ctx.issues),
        "warnings": len(ctx.warnings),
        "issues": [issue.as_dict() for issue in ctx.issues],
        "warning_items": [issue.as_dict() for issue in ctx.warnings],
    }
    if args.json:
        json_path = Path(args.json)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    if not args.quiet:
        for issue in ctx.issues:
            print(f"ERROR [{issue.rule}] {issue.path}" + (f"#{issue.section}" if issue.section else "") + f": {issue.message}")
        for issue in ctx.warnings:
            print(f"WARN  [{issue.rule}] {issue.path}" + (f"#{issue.section}" if issue.section else "") + f": {issue.message}")
        print(
            f"检查完成：{ctx.checked_pages} 页，error={len(ctx.issues)} warning={len(ctx.warnings)}"
        )
    return 1 if ctx.issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
