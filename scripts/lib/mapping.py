"""source → docs 映射、拆分页规划与链接重写。"""

from __future__ import annotations

import fnmatch
import os
import posixpath
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .sections import Document, Section, logical_end_line, parse_document, slugify

CLI_LINK_RE = re.compile(
    r"(?<![\w/])(?P<prefix>(?:\.\./|\./)*)reference/cli\.md(?P<frag>#[A-Za-z0-9_.:\-]+)?"
)
SETTINGS_LINK_RE = re.compile(
    r"(?<![\w/])(?P<prefix>(?:\.\./|\./)*)reference/settings\.md(?P<frag>#[A-Za-z0-9_.:\-]+)?"
)
CLI_SHORT_LINK_RE = re.compile(
    r"(?<![\w/])(?P<prefix>(?:\.\./|\./)*)cli\.md(?P<frag>#[A-Za-z0-9_.:\-]+)?"
)
SETTINGS_SHORT_LINK_RE = re.compile(
    r"(?<![\w/])(?P<prefix>(?:\.\./|\./)*)settings\.md(?P<frag>#[A-Za-z0-9_.:\-]+)?"
)
CONTRIBUTING_LINK_RE = re.compile(
    r"(?<![\w/])(?P<prefix>(?:\.\./|\./)*)reference/contributing\.md"
)
CONTRIBUTING_SHORT_LINK_RE = re.compile(
    r"(?<![\w/])(?P<prefix>(?:\.\./|\./)*)contributing\.md"
)
INLINE_ANCHOR_HREF_RE = re.compile(r'href="#(uv(?:-[A-Za-z0-9_.:\-]+)?)"')
INLINE_ANCHOR_MD_RE = re.compile(r"\]\(#(uv(?:-[A-Za-z0-9_.:\-]+)?)\)")
INLINE_CODE_SPAN_RE = re.compile(r"(`+)(.+?)\1")
FENCE_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})")


@dataclass
class PagePlan:
    source_rel: str
    target_rel: str  # relative to docs/
    kind: str  # page | cli | cli-index | settings | environment | manual | source_only
    sections: list[Section] = field(default_factory=list)
    group_key: str | None = None


@dataclass
class LinkContext:
    cli_commands: list[str] = field(default_factory=list)  # slug 形式，如 ["uv", "uv-add"]
    settings_groups: dict[str, str] = field(default_factory=dict)  # setting key -> target rel
    cli_source: str = "reference/cli.md"
    settings_source: str = "reference/settings.md"
    contributing_to: str = "https://github.com/astral-sh/uv/blob/main/CONTRIBUTING.md"


@dataclass
class SectionPair:
    source: Section
    target: Section | None
    expected_level: int
    match: str  # key | order | none


def load_config(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def _matches_any(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, pattern) for pattern in patterns)


def classify_source(source_rel: str, config: dict) -> str:
    """返回 page / cli / settings / environment / manual / source_only / excluded。"""
    if _matches_any(source_rel, config.get("exclude", [])):
        return "excluded"
    if _matches_any(source_rel, config.get("manual", [])):
        return "manual"
    if _matches_any(source_rel, config.get("source_only", [])):
        return "source_only"
    splits = config.get("splits", {})
    if source_rel == splits.get("cli", {}).get("source"):
        return "cli"
    if source_rel == splits.get("settings", {}).get("source"):
        return "settings"
    if source_rel == splits.get("environment", {}).get("source"):
        return "environment"
    return "page"


def heading_key(section: Section) -> str:
    return section.anchor or slugify(section.heading_text)


def cli_slug(command_key: str) -> str:
    """支持 'uv auth' 与 slug 形式 'uv-auth' 两种 key。"""
    key = command_key.strip()
    if key == "uv":
        return "index"
    if key.startswith("uv-"):
        return key[3:]
    return key.removeprefix("uv ").strip().replace(" ", "-")


def descendants(doc: Document, section: Section) -> list[Section]:
    end = logical_end_line(doc, section)
    return [s for s in doc.sections if section.start_line < s.start_line < end]


def plans_for_source(source_rel: str, doc: Document, config: dict) -> list[PagePlan]:
    kind = classify_source(source_rel, config)
    if kind in {"excluded", "source_only"}:
        return [PagePlan(source_rel, "", kind, doc.sections)]
    if kind == "manual":
        return [PagePlan(source_rel, source_rel, "manual", doc.sections)]
    if kind == "environment":
        return [PagePlan(source_rel, source_rel, "environment", doc.sections)]

    if kind == "cli":
        target_dir = config["splits"]["cli"]["target_dir"]
        index_key = config["splits"]["cli"].get("index_key", "uv")
        plans: list[PagePlan] = []
        for section in doc.sections:
            if section.level != 2:
                continue
            key = heading_key(section)
            slug = cli_slug(key)
            page_kind = "cli-index" if key == index_key else "cli"
            plans.append(
                PagePlan(
                    source_rel,
                    posixpath.join(target_dir, f"{slug}.md"),
                    page_kind,
                    [section, *descendants(doc, section)],
                    group_key=key,
                )
            )
        return plans

    if kind == "settings":
        groups = config["splits"]["settings"]["groups"]
        group_lookup = {slugify(name): target for name, target in groups.items()}
        plans = []
        for section in doc.sections:
            if section.level != 2:
                continue
            key = heading_key(section)
            target = group_lookup.get(key)
            if not target:
                continue
            plans.append(
                PagePlan(
                    source_rel,
                    target,
                    "settings",
                    [section, *descendants(doc, section)],
                    group_key=key,
                )
            )
        return plans

    return [PagePlan(source_rel, source_rel, "page", doc.sections)]


def target_level(plan: PagePlan, source_section: Section, target_doc: Document | None) -> int:
    """计算源章节在目标页中的标题层级。

    普通页保持层级；CLI/settings 拆分页的主命令/分组降为 H1，子章节优先沿用
    目标页中同名标题的层级（不同命令页的子命令层级并不统一）。
    """
    if plan.kind in {"page", "environment", "manual"}:
        return source_section.level
    if plan.kind in {"cli", "cli-index", "settings"}:
        if source_section is plan.sections[0]:
            return 1
        if target_doc is not None:
            key = heading_key(source_section)
            for candidate in target_doc.sections:
                if heading_key(candidate) == key:
                    return candidate.level
        if plan.kind == "cli":
            # 默认与同页其它子命令多数层级一致，找不到时用 2。
            levels = [
                s.level
                for s in plan.sections[1:]
                if target_doc is None or heading_key(s) not in {heading_key(t) for t in target_doc.sections}
            ]
            return 2
        return 2
    return source_section.level


def align_plan(
    plan: PagePlan,
    target_doc: Document | None,
    state_entries: list[dict] | None = None,
) -> list[SectionPair]:
    """把源 page plan 的章节与目标页章节对齐。

    优先级：
    1. 翻译状态中记录的 target_key（中文标题可能没有英文锚点）；
    2. 章节 key（显式英文锚点/slug）匹配；
    3. 按顺序兜底。
    """
    if target_doc is None:
        return [SectionPair(section, None, 0, "none") for section in plan.sections]

    unused = list(range(len(target_doc.sections)))
    pairs: list[SectionPair | None] = [None] * len(plan.sections)
    state_by_key: dict[str, list[dict]] = {}
    for entry in state_entries or []:
        state_by_key.setdefault(entry.get("key", ""), []).append(entry)

    def take_target(ordinal: int, source_section: Section, matcher, match: str) -> None:
        for idx in unused:
            if matcher(target_doc.sections[idx]):
                unused.remove(idx)
                target_section = target_doc.sections[idx]
                pairs[ordinal] = SectionPair(
                    source_section, target_section, target_section.level, match
                )
                return

    # 1) 状态中的 target_key
    occurrences: dict[str, int] = {}
    for ordinal, source_section in enumerate(plan.sections):
        occurrence = occurrences.get(source_section.key, 0)
        occurrences[source_section.key] = occurrence + 1
        entries = state_by_key.get(source_section.key, [])
        if occurrence >= len(entries):
            continue
        target_key = entries[occurrence].get("target_key")
        if target_key:
            take_target(
                ordinal,
                source_section,
                lambda candidate, key=target_key: heading_key(candidate) == key,
                "state",
            )

    # 2) 章节 key 匹配
    for ordinal, source_section in enumerate(plan.sections):
        if pairs[ordinal] is not None:
            continue
        source_key = heading_key(source_section)
        take_target(
            ordinal,
            source_section,
            lambda candidate, key=source_key: heading_key(candidate) == key,
            "key",
        )

    # 3) 顺序兜底；显式标记为新增的章节不占用旧章节槽位
    occurrences = {}
    for ordinal, source_section in enumerate(plan.sections):
        occurrence = occurrences.get(source_section.key, 0)
        occurrences[source_section.key] = occurrence + 1
        entry_list = state_by_key.get(source_section.key, [])
        entry = entry_list[occurrence] if occurrence < len(entry_list) else None
        if pairs[ordinal] is not None:
            continue
        if entry and entry.get("new"):
            pairs[ordinal] = SectionPair(source_section, None, 0, "new")
            continue
        if ordinal in unused:
            chosen = ordinal
            unused.remove(chosen)
        elif unused:
            chosen = unused.pop(0)
        else:
            pairs[ordinal] = SectionPair(source_section, None, 0, "none")
            continue
        target_section = target_doc.sections[chosen]
        pairs[ordinal] = SectionPair(
            source_section, target_section, target_section.level, "order"
        )

    return [pair for pair in pairs if pair is not None]


def front_matter_keys(config: dict, target_rel: str) -> list[str]:
    patterns = config.get("front_matter", {}).get("patterns", {})
    for pattern, keys in patterns.items():
        if fnmatch.fnmatch(target_rel, pattern):
            return list(keys)
    return list(config.get("front_matter", {}).get("default", []))


def build_link_context(
    cli_doc: Document | None,
    settings_doc: Document | None,
    config: dict,
) -> LinkContext:
    context = LinkContext()
    if cli_doc is not None:
        context.cli_commands = [
            heading_key(section) for section in cli_doc.sections if section.level == 2
        ]
    if settings_doc is not None:
        groups = config["splits"]["settings"]["groups"]
        group_lookup = {slugify(name): target for name, target in groups.items()}
        for section in settings_doc.sections:
            if section.level == 2:
                continue
            key = heading_key(section)
            # 找到该设置所属的顶层分组
            owning = None
            for candidate in settings_doc.sections:
                if (
                    candidate.level == 2
                    and candidate.start_line < section.start_line
                    < logical_end_line(settings_doc, candidate)
                ):
                    owning = heading_key(candidate)
                    break
            if owning and owning in group_lookup:
                context.settings_groups.setdefault(key, group_lookup[owning])
    contributing = config.get("link_rewrites", {}).get("contributing", {})
    if contributing.get("to"):
        context.contributing_to = contributing["to"]
    return context


def _relative_target(target_page_rel: str, current_page_rel: str) -> str:
    current_dir = posixpath.dirname(current_page_rel) or "."
    relative = posixpath.relpath(target_page_rel, current_dir)
    return relative


def cli_fragment_to_page(fragment: str, commands: list[str]) -> str:
    """uv-tool-run -> tool.md#uv-tool-run；uv-auth -> auth.md。

    commands 中存的是标题 slug（如 uv-auth、uv-tool）。
    """
    normalized = fragment.lstrip("#")
    best: str | None = None
    for command in commands:
        if normalized == command or normalized.startswith(command + "-"):
            if best is None or len(command) > len(best):
                best = command
    if best is None:
        return "index.md"
    slug = cli_slug(best)
    if best == "uv":
        return "index.md"
    if normalized == best:
        return f"{slug}.md"
    return f"{slug}.md#{normalized}"


def settings_fragment_to_page(
    fragment: str | None, context: LinkContext
) -> str:
    if not fragment:
        return "reference/settings/project-metadata.md"
    key = fragment.lstrip("#")
    return context.settings_groups.get(key, "reference/settings/project-metadata.md")


def _rewrite_outside_code(text: str, replacer) -> str:
    lines = text.splitlines(keepends=True)
    fence: str | None = None
    output: list[str] = []
    for line in lines:
        match = FENCE_RE.match(line)
        if fence is None and match:
            fence = match.group(1)[0]
            output.append(line)
            continue
        if fence is not None:
            output.append(line)
            if match and match.group(1)[0] == fence:
                fence = None
            continue
        output.append(replacer(line))
    return "".join(output)


def rewrite_links(text: str, target_rel: str, context: LinkContext) -> str:
    """把上游聚合页链接重写为拆分后的目标页，并修复 CLI index 页内锚点。"""

    def apply_outside_inline_code(line: str, func) -> str:
        parts: list[str] = []
        last = 0
        for match in INLINE_CODE_SPAN_RE.finditer(line):
            parts.append(func(line[last : match.start()]))
            parts.append(match.group(0))
            last = match.end()
        parts.append(func(line[last:]))
        return "".join(parts)

    def rewrite_segment(segment: str) -> str:
        def cli_repl(match: re.Match[str]) -> str:
            fragment = (match.group("frag") or "").lstrip("#")
            page = cli_fragment_to_page(fragment, context.cli_commands) if fragment else "index.md"
            if page.startswith("index.md"):
                suffix = page[len("index.md"):]
                path = _relative_target("reference/cli/index.md", target_rel) + suffix
            else:
                path = _relative_target(posixpath.join("reference/cli", page.split("#")[0]), target_rel)
                if "#" in page:
                    path += "#" + page.split("#", 1)[1]
            return path

        def settings_repl(match: re.Match[str]) -> str:
            fragment = match.group("frag")
            page = settings_fragment_to_page(fragment, context)
            relative = _relative_target(page, target_rel)
            if fragment:
                relative += "#" + fragment.lstrip("#")
            return relative

        segment = CLI_LINK_RE.sub(cli_repl, segment)
        segment = CLI_SHORT_LINK_RE.sub(cli_repl, segment)
        segment = SETTINGS_LINK_RE.sub(settings_repl, segment)
        segment = SETTINGS_SHORT_LINK_RE.sub(settings_repl, segment)
        segment = CONTRIBUTING_LINK_RE.sub(context.contributing_to, segment)
        segment = CONTRIBUTING_SHORT_LINK_RE.sub(context.contributing_to, segment)

        # CLI index 页内断链：仅在该页上把 #uv-* 指向拆分页
        if target_rel == "reference/cli/index.md":
            def anchor_repl(match: re.Match[str]) -> str:
                fragment = match.group(1)
                page = cli_fragment_to_page(fragment, context.cli_commands)
                return f'href="{page}"'

            segment = INLINE_ANCHOR_HREF_RE.sub(anchor_repl, segment)

            def md_anchor_repl(match: re.Match[str]) -> str:
                fragment = match.group(1)
                page = cli_fragment_to_page(fragment, context.cli_commands)
                return f"]({page})"

            segment = INLINE_ANCHOR_MD_RE.sub(md_anchor_repl, segment)
        return segment

    def replace_line(line: str) -> str:
        return apply_outside_inline_code(line, rewrite_segment)

    return _rewrite_outside_code(text, replace_line)


def load_source_document(path: Path) -> Document:
    return parse_document(path.read_text(encoding="utf-8"))
