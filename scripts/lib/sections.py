"""Markdown 章节与块的轻量解析。

设计目标：
- 保留原始行/字节，写回时未变化的部分可以原样复用；
- 按 ATX 标题切分章节，屏蔽 fenced code block 内的 ``#``；
- 按自然块（段落、代码块、列表、admonition、CLI HTML 等）切分，用于增量 diff；
- 同时提供 raw/semantic 两种哈希，避免上游重新折行造成假变化。
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Iterator, Literal

BlockKind = Literal[
    "paragraph",
    "list",
    "code",
    "html",
    "cli-heading",
    "cli-dl",
    "admonition",
    "tab",
    "table",
    "blockquote",
    "blank",
]

HEADING_RE = re.compile(r"^( {0,3})(#{1,6})[ \t]+(.*?)[ \t]*$")
FENCE_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$")
BRACED_ANCHOR_RE = re.compile(r"\{#([A-Za-z0-9_.:\-]+)\}")
ATTR_ANCHOR_RE = re.compile(r"\{:\s*#([A-Za-z0-9_.:\-]+)\s*\}")
MD_LINK_RE = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
INLINE_CODE_RE = re.compile(r"`([^`]*)`")
HTML_TAG_RE = re.compile(r"<[^>]+>")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
CLI_H3_RE = re.compile(r'<h3 class="cli-reference">[^<]*</h3>')
CLI_DL_START_RE = re.compile(r'<dl class="cli-reference">')
CLI_DL_END_RE = re.compile(r"</dl>")
CLI_ENTRY_RE = re.compile(
    r"<dt\b(?P<dt_attrs>[^>]*)>(?P<dt>.*?)</dt>\s*"
    r"<dd\b(?P<dd_attrs>[^>]*)>(?P<dd>.*?)</dd>",
    re.S,
)
DT_ID_RE = re.compile(r'\bid="([^"]+)"')
HREF_RE = re.compile(r'\bhref="([^"]+)"')
CODE_INNER_RE = re.compile(r"<code>(.*?)</code>", re.S)
CJK_RE = re.compile(r"[㐀-䶿一-鿿豈-﫿]")
LIST_RE = re.compile(r"^\s{0,6}([-*+]|\d+[.)])\s+")
ADMONITION_RE = re.compile(r"^\s*(?:!!!|\?\?\?\+?)\s+\S+")
TAB_RE = re.compile(r'^\s*=== "?.*"?\s*$')


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def has_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text))


def strip_inline(text: str) -> str:
    """去掉 Markdown/HTML 行内标记，得到用于匹配与 slug 的纯文本。"""
    text = HTML_COMMENT_RE.sub("", text)
    text = BRACED_ANCHOR_RE.sub("", text)
    text = ATTR_ANCHOR_RE.sub("", text)
    text = MD_IMAGE_RE.sub(r"\1", text)
    text = MD_LINK_RE.sub(r"\1", text)
    text = INLINE_CODE_RE.sub(r"\1", text)
    text = HTML_TAG_RE.sub("", text)
    text = text.replace("**", "").replace("__", "").replace("*", "")
    return re.sub(r"\s+", " ", text).strip()


def slugify(text: str) -> str:
    plain = strip_inline(text).lower()
    plain = re.sub(r"[^\w\s\-.]", "", plain, flags=re.UNICODE)
    plain = re.sub(r"[\s_]+", "-", plain)
    plain = re.sub(r"-{2,}", "-", plain)
    return plain.strip("-.")


def extract_anchor(heading: str) -> str | None:
    match = BRACED_ANCHOR_RE.search(heading) or ATTR_ANCHOR_RE.search(heading)
    return match.group(1) if match else None


def normalize_prose(text: str) -> str:
    """prose 的语义哈希：折叠所有空白差异（上游重新折行不应触发翻译）。"""
    return re.sub(r"\s+", " ", text).strip()


def normalize_code(text: str) -> str:
    """代码块：只去掉行尾空白，保留行结构与缩进。"""
    return "\n".join(line.rstrip() for line in text.splitlines()).strip("\n")


def semantic_hash(text: str, kind: str = "paragraph") -> str:
    normalized = normalize_code(text) if kind == "code" else normalize_prose(text)
    return sha256_text(normalized)


@dataclass
class Block:
    kind: BlockKind
    raw: str
    start_line: int  # 相对 section 起点的行号
    end_line: int

    @property
    def raw_hash(self) -> str:
        return sha256_text(self.raw)

    @property
    def semantic_hash(self) -> str:
        return semantic_hash(self.raw, self.kind)


@dataclass
class Section:
    key: str
    level: int
    heading_raw: str
    heading_text: str
    anchor: str | None
    body_raw: str
    start_line: int  # 文档内 0-based
    end_line: int
    ordinal: int = 0

    @property
    def raw(self) -> str:
        return self.heading_raw + self.body_raw

    @property
    def raw_hash(self) -> str:
        return sha256_text(self.raw)

    @property
    def heading_semantic_hash(self) -> str:
        return sha256_text(normalize_prose(self.heading_text))

    @property
    def body_semantic_hash(self) -> str:
        return semantic_hash(self.body_raw)

    @property
    def semantic_hash(self) -> str:
        return sha256_text(
            normalize_prose(self.heading_text) + "\n" + normalize_prose(self.body_raw)
        )

    def blocks(self) -> list[Block]:
        return split_blocks(self.body_raw, base_line=self.start_line + 1)


@dataclass
class CliEntry:
    entry_id: str
    dt_raw: str
    dd_raw: str
    href: str | None
    code_texts: list[str]

    @property
    def semantic_hash(self) -> str:
        # 选项名/锚点必须稳定；只把 dd 的自然语言纳入变化判断。
        return sha256_text(
            self.entry_id + "\n" + normalize_prose(self.dd_raw)
        )


@dataclass
class Document:
    text: str
    front_matter_raw: str
    preamble_raw: str
    sections: list[Section]
    body_start_line: int = 0

    def section_by_key(self, key: str) -> Section | None:
        for section in self.sections:
            if section.key == key:
                return section
        return None

    def children_of(self, section: Section) -> list[Section]:
        end = logical_end_line(self, section)
        return [
            candidate
            for candidate in self.sections
            if section.start_line < candidate.start_line < end
            and candidate.level > section.level
        ]


def logical_end_line(doc: Document, section: Section) -> int:
    """章节在层级意义上的结束行：下一个同级或更高级标题，或文档末尾。"""
    for candidate in doc.sections[section.ordinal + 1 :]:
        if candidate.level <= section.level:
            return candidate.start_line
    return len(doc.text.splitlines()) + 1


def parse_document(text: str, *, front_matter: bool = True) -> Document:
    lines = text.splitlines(keepends=True)
    front_matter_raw = ""
    body_start = 0

    if front_matter and lines and lines[0].lstrip("﻿").strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() in {"---", "..."}:
                front_matter_raw = "".join(lines[: idx + 1])
                body_start = idx + 1
                break

    sections: list[Section] = []
    preamble_lines: list[str] = []
    current_heading_raw = ""
    current_heading_text = ""
    current_level = 0
    current_anchor: str | None = None
    current_body: list[str] = []
    current_start = body_start
    fence: str | None = None
    ordinal = 0

    def flush() -> None:
        nonlocal current_heading_raw, current_heading_text, current_level
        nonlocal current_anchor, current_body, current_start, ordinal
        if current_level == 0:
            return
        body_raw = "".join(current_body)
        key = current_anchor or slugify(current_heading_text)
        sections.append(
            Section(
                key=key,
                level=current_level,
                heading_raw=current_heading_raw,
                heading_text=strip_inline(current_heading_text),
                anchor=current_anchor,
                body_raw=body_raw,
                start_line=current_start,
                end_line=current_start + 1 + len(current_body),
                ordinal=ordinal,
            )
        )
        ordinal += 1
        current_heading_raw = ""
        current_heading_text = ""
        current_level = 0
        current_anchor = None
        current_body = []

    for idx in range(body_start, len(lines)):
        line = lines[idx]
        if fence is not None:
            current_body.append(line) if current_level else preamble_lines.append(line)
            match = FENCE_RE.match(line)
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                fence = None
            continue
        fence_match = FENCE_RE.match(line)
        if fence_match:
            fence = fence_match.group(1)
            if current_level:
                current_body.append(line)
            else:
                preamble_lines.append(line)
            continue
        heading_match = HEADING_RE.match(line.rstrip("\n"))
        if heading_match:
            flush()
            current_start = idx
            current_heading_raw = line
            current_level = len(heading_match.group(2))
            current_heading_text = heading_match.group(3)
            current_anchor = extract_anchor(current_heading_text)
            continue
        if current_level:
            current_body.append(line)
        else:
            preamble_lines.append(line)

    flush()
    preamble_raw = "".join(preamble_lines)
    return Document(
        text=text,
        front_matter_raw=front_matter_raw,
        preamble_raw=preamble_raw,
        sections=sections,
        body_start_line=body_start,
    )


def _is_list_line(line: str) -> bool:
    return bool(LIST_RE.match(line)) or bool(re.match(r"^\s{2,}\S", line))


def split_blocks(body: str, *, base_line: int = 0) -> list[Block]:
    """把 section body 切成自然块。空行作为分隔符，不产生 block。"""
    lines = body.splitlines(keepends=True)
    blocks: list[Block] = []
    idx = 0
    total = len(lines)

    def add(kind: BlockKind, start: int, end: int) -> None:
        raw = "".join(lines[start:end])
        blocks.append(Block(kind=kind, raw=raw, start_line=base_line + start, end_line=base_line + end))

    while idx < total:
        line = lines[idx]
        stripped = line.strip()
        if not stripped:
            idx += 1
            continue

        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            start = idx
            idx += 1
            while idx < total:
                candidate = lines[idx]
                idx += 1
                close = FENCE_RE.match(candidate)
                if close and close.group(1)[0] == marker[0] and len(close.group(1)) >= len(marker):
                    break
            add("code", start, idx)
            continue

        if CLI_H3_RE.search(line):
            add("cli-heading", idx, idx + 1)
            idx += 1
            continue
        if CLI_DL_START_RE.search(line):
            start = idx
            while idx < total and not CLI_DL_END_RE.search(lines[idx]):
                idx += 1
            idx = min(idx + 1, total)
            add("cli-dl", start, idx)
            continue

        if ADMONITION_RE.match(line) or TAB_RE.match(line):
            kind: BlockKind = "admonition" if ADMONITION_RE.match(line) else "tab"
            start = idx
            idx += 1
            while idx < total:
                candidate = lines[idx]
                if not candidate.strip():
                    idx += 1
                    # 空行后若已回到顶层，则结束
                    if idx < total and not re.match(r"^\s{4,}", lines[idx]):
                        break
                    continue
                if re.match(r"^\s{4,}", candidate):
                    idx += 1
                    continue
                break
            add(kind, start, idx)
            continue

        if _is_list_line(line):
            start = idx
            idx += 1
            while idx < total and lines[idx].strip() and (
                _is_list_line(lines[idx]) or re.match(r"^\s{2,}", lines[idx])
            ):
                idx += 1
            add("list", start, idx)
            continue

        if stripped.startswith("|"):
            start = idx
            while idx < total and lines[idx].strip().startswith("|"):
                idx += 1
            add("table", start, idx)
            continue

        if stripped.startswith(">"):
            start = idx
            while idx < total and lines[idx].strip().startswith(">"):
                idx += 1
            add("blockquote", start, idx)
            continue

        if stripped.startswith("<"):
            start = idx
            while idx < total and lines[idx].strip():
                idx += 1
            add("html", start, idx)
            continue

        start = idx
        idx += 1
        while idx < total and lines[idx].strip():
            if FENCE_RE.match(lines[idx]) or HEADING_RE.match(lines[idx].rstrip("\n")):
                break
            if CLI_H3_RE.search(lines[idx]) or CLI_DL_START_RE.search(lines[idx]):
                break
            idx += 1
        add("paragraph", start, idx)

    return blocks


def parse_cli_dl(raw: str) -> list[CliEntry]:
    """解析 <dl class="cli-reference"> 中的 <dt>/<dd> 条目。"""
    entries: list[CliEntry] = []
    for match in CLI_ENTRY_RE.finditer(raw):
        dt_raw = match.group("dt")
        dd_raw = match.group("dd")
        entry_id_match = DT_ID_RE.search(match.group("dt_attrs")) or DT_ID_RE.search(match.group("dt"))
        href_match = HREF_RE.search(dt_raw)
        entries.append(
            CliEntry(
                entry_id=entry_id_match.group(1) if entry_id_match else "",
                dt_raw=dt_raw,
                dd_raw=dd_raw,
                href=href_match.group(1) if href_match else None,
                code_texts=CODE_INNER_RE.findall(dt_raw),
            )
        )
    return entries


def render_cli_dl(prefix: str, entries: list[CliEntry], suffix: str = "</dl>") -> str:
    """把条目重新渲染为 <dl> 文本；prefix 保留到首个 <dt> 之前的空白。"""
    parts = [prefix]
    for entry in entries:
        parts.append(f'<dt id="{entry.entry_id}">{entry.dt_raw}</dt><dd>{entry.dd_raw}</dd>')
    parts.append(suffix)
    return "\n".join(parts)


def iter_blocks(document: Document) -> Iterator[tuple[Section, Block]]:
    for section in document.sections:
        for block in section.blocks():
            yield section, block


def count_english_words(text: str) -> int:
    return len(re.findall(r"[A-Za-z][A-Za-z'\-]*", strip_inline(text)))
