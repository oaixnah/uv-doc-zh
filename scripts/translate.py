#!/usr/bin/env python3
"""增量翻译编排。

用法：
    uv run scripts/translate.py --seed          # 建立 .translate/state.json 基线
    uv run scripts/translate.py --dry-run       # 查看待翻译章节与预估成本
    uv run scripts/translate.py --execute       # 调用 Claude Code 执行翻译
    uv run scripts/translate.py --execute --files guides/scripts.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import fnmatch
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from lib.llm import ClaudeTranslator, MockTranslator, Translator, glossary_hits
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
    normalize_code,
    parse_cli_dl,
    parse_document,
    semantic_hash,
    sha256_text,
    split_blocks,
)
from lib.state import (
    empty_memory,
    empty_translate_state,
    load_json,
    save_json_atomic,
)

BAD_HTML_RE = re.compile(r"<(script|iframe|object|embed)\b|\son[a-z]+\s*=", re.I)


@dataclass
class SectionTask:
    source: Section
    old_source: Section | None
    target: Section | None
    state: dict | None
    drift: bool = False


@dataclass
class PageTask:
    plan: PagePlan
    target_rel: str
    target_text: str | None
    target_doc: Document | None
    sections: list[SectionTask] = field(default_factory=list)
    is_new_page: bool = False


@dataclass
class Stats:
    pages: int = 0
    sections: int = 0
    blocks: int = 0
    chars: int = 0
    skipped_drift: int = 0
    skipped_deleted: int = 0


def git_show(ref: str, path: str) -> str | None:
    result = subprocess.run(
        ["git", "show", f"{ref}:{path}"],
        capture_output=True,
        text=True,
    )
    return result.stdout if result.returncode == 0 else None


def keyed_sections(doc: Document | None) -> dict[str, list[Section]]:
    result: dict[str, list[Section]] = {}
    if doc is None:
        return result
    for section in doc.sections:
        result.setdefault(section.key, []).append(section)
    return result


def nth(mapping: dict[str, list], key: str, occurrence: int = 0):
    items = mapping.get(key, [])
    return items[occurrence] if occurrence < len(items) else None


def keyed_entries(entries: list[dict]) -> dict[str, list[dict]]:
    result: dict[str, list[dict]] = {}
    for entry in entries:
        result.setdefault(entry.get("key", ""), []).append(entry)
    return result


def seed_state(
    config: dict,
    source_dir: Path,
    docs_dir: Path,
    state_path: Path,
    source_ref: str | None,
) -> int:
    state = empty_translate_state()
    state["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    state["source_ref"] = source_ref
    pages = 0
    for source_path in sorted(source_dir.rglob("*.md")):
        source_rel = source_path.relative_to(source_dir).as_posix()
        source_doc = parse_document(source_path.read_text(encoding="utf-8"))
        for plan in plans_for_source(source_rel, source_doc, config):
            if plan.kind in {"manual", "source_only"} or not plan.target_rel:
                continue
            target_path = docs_dir / plan.target_rel
            if not target_path.exists():
                continue
            target_doc = parse_document(target_path.read_text(encoding="utf-8"))
            entries = []
            for pair in align_plan(plan, target_doc):
                blocks_map: list[list[int]] = []
                if pair.target is not None:
                    source_blocks = split_blocks(pair.source.body_raw)
                    target_blocks = split_blocks(pair.target.body_raw)
                    if len(source_blocks) == len(target_blocks):
                        blocks_map = [[idx, idx] for idx in range(len(source_blocks))]
                entries.append(
                    {
                        "key": pair.source.key,
                        "source_level": pair.source.level,
                        "target_level": pair.target.level if pair.target else None,
                        "target_key": pair.target.key if pair.target else None,
                        "source_semantic_hash": pair.source.semantic_hash,
                        "target_raw_hash": pair.target.raw_hash if pair.target else None,
                        "status": "translated" if pair.target else "missing",
                        "blocks": blocks_map,
                        "manual_drift": False,
                    }
                )
            state["pages"][plan.target_rel] = {
                "source": source_rel,
                "source_ref": source_ref,
                "target_kind": plan.kind,
                "sections": entries,
            }
            pages += 1
    save_json_atomic(state_path, state)
    return pages


def build_page_tasks(
    config: dict,
    source_dir: Path,
    docs_dir: Path,
    state: dict,
    base_ref: str,
    files_filter: list[str] | None = None,
    targets_filter: list[str] | None = None,
) -> list[PageTask]:
    tasks: list[PageTask] = []
    for source_path in sorted(source_dir.rglob("*.md")):
        source_rel = source_path.relative_to(source_dir).as_posix()
        if files_filter and not any(source_rel == item or source_rel.startswith(item.rstrip("/") + "/") for item in files_filter):
            continue
        source_doc = parse_document(source_path.read_text(encoding="utf-8"))
        old_text = git_show(base_ref, f"{source_dir.as_posix()}/{source_rel}")
        old_doc = parse_document(old_text) if old_text else None
        for plan in plans_for_source(source_rel, source_doc, config):
            if plan.kind in {"manual", "source_only"} or not plan.target_rel:
                continue
            if targets_filter and not any(
                fnmatch.fnmatch(plan.target_rel, pattern) or plan.target_rel == pattern
                for pattern in targets_filter
            ):
                continue
            target_path = docs_dir / plan.target_rel
            target_text = target_path.read_text(encoding="utf-8") if target_path.exists() else None
            target_doc = parse_document(target_text) if target_text else None
            state_page = state.get("pages", {}).get(plan.target_rel)
            task = PageTask(
                plan=plan,
                target_rel=plan.target_rel,
                target_text=target_text,
                target_doc=target_doc,
                is_new_page=target_text is None,
            )
            state_entries = state_page.get("sections", []) if state_page else []
            state_map = keyed_entries(state_entries)
            old_map = keyed_sections(old_doc)
            pairs = align_plan(plan, target_doc, state_entries)
            occurrences: dict[str, int] = {}
            for pair in pairs:
                occurrence = occurrences.get(pair.source.key, 0)
                occurrences[pair.source.key] = occurrence + 1
                state_entry = nth(state_map, pair.source.key, occurrence)
                old_source = nth(old_map, pair.source.key, occurrence)
                if state_entry is None:
                    changed = True
                else:
                    changed = state_entry.get("source_semantic_hash") != pair.source.semantic_hash
                    if state_entry.get("new") and pair.target is None:
                        changed = True
                drift = False
                if pair.target is not None and state_entry and state_entry.get("target_raw_hash"):
                    drift = pair.target.raw_hash != state_entry["target_raw_hash"]
                if changed or drift:
                    task.sections.append(
                        SectionTask(
                            source=pair.source,
                            old_source=old_source,
                            target=pair.target,
                            state=state_entry,
                            drift=drift,
                        )
                    )
            if task.is_new_page or task.sections:
                tasks.append(task)
    return tasks


def summarize(tasks: list[PageTask]) -> Stats:
    stats = Stats()
    for task in tasks:
        stats.pages += 1
        for item in task.sections:
            stats.sections += 1
            stats.chars += len(item.source.raw) + len(item.target.raw if item.target else "")
            blocks = split_blocks(item.source.body_raw)
            stats.blocks += len(blocks)
    return stats


def ensure_blank_line(text: str) -> str:
    text = text.rstrip("\n") + "\n"
    return text + "\n"


def translate_cli_dl(
    translator: Translator,
    *,
    source_path: str,
    target_rel: str,
    old_raw: str,
    new_raw: str,
    target_raw: str,
    glossary: dict,
) -> tuple[str, int] | None:
    """按 <dt id> 条目增量翻译 CLI 参考表；无法解析时返回 None（回退整块翻译）。"""
    old_entries = {entry.entry_id: entry for entry in parse_cli_dl(old_raw) if entry.entry_id}
    new_entries = parse_cli_dl(new_raw)
    target_entries = {entry.entry_id: entry for entry in parse_cli_dl(target_raw) if entry.entry_id}
    if not new_entries or any(not entry.entry_id for entry in new_entries):
        return None

    payload_blocks: list[dict] = []
    for entry in new_entries:
        old_entry = old_entries.get(entry.entry_id)
        target_entry = target_entries.get(entry.entry_id)
        if old_entry and target_entry and old_entry.semantic_hash == entry.semantic_hash:
            continue
        payload_blocks.append(
            {
                "id": f"cli:{entry.entry_id}",
                "old_source": old_entry.dd_raw if old_entry else "",
                "new_source": entry.dd_raw,
                "old_target": target_entry.dd_raw if target_entry else "",
            }
        )
    translated: dict[str, str] = {}
    if payload_blocks:
        result = translator.translate(
            {
                "task": "update_blocks",
                "source_path": source_path,
                "target_path": target_rel,
                "glossary": glossary_hits(new_raw, glossary),
                "blocks": payload_blocks,
            }
        )
        translated = {item["id"]: item["text"] for item in result.get("blocks", [])}
        if len(translated) != len(payload_blocks):
            raise RuntimeError("模型返回的 CLI 条目数量与请求不一致")

    parts = ['<dl class="cli-reference">']
    for entry in new_entries:
        key = f"cli:{entry.entry_id}"
        if key in translated:
            dd = translated[key]
        elif entry.entry_id in target_entries:
            dd = target_entries[entry.entry_id].dd_raw
        else:
            dd = entry.dd_raw
        parts.append(f'<dt id="{entry.entry_id}">{entry.dt_raw}</dt><dd>{dd}</dd>')
    parts.append("</dl>")
    return "\n".join(parts), len(payload_blocks)


def translate_blocks(
    translator: Translator,
    *,
    source_path: str,
    target_rel: str,
    old_source: Section,
    new_source: Section,
    target_section: Section,
    glossary: dict,
    link_context: LinkContext,
) -> tuple[str, int] | None:
    """尝试块级回填；无法可靠对齐时返回 None。"""
    old_source_blocks = split_blocks(old_source.body_raw)
    new_source_blocks = split_blocks(new_source.body_raw)
    target_blocks = split_blocks(target_section.body_raw)
    if len(old_source_blocks) != len(target_blocks) or not old_source_blocks:
        return None

    matcher = difflib.SequenceMatcher(
        a=[block.semantic_hash for block in old_source_blocks],
        b=[block.semantic_hash for block in new_source_blocks],
        autojunk=False,
    )
    payload_blocks: list[dict] = []
    replacements: dict[int, str] = {}
    cli_translated = 0

    def handle_cli(old_idx: int | None, new_idx: int) -> bool:
        nonlocal cli_translated
        new_block = new_source_blocks[new_idx]
        if new_block.kind != "cli-dl":
            return False
        old_block = old_source_blocks[old_idx] if old_idx is not None else None
        target_block = target_blocks[old_idx] if old_idx is not None and old_idx < len(target_blocks) else None
        if old_block is not None and old_block.kind != "cli-dl":
            return False
        if target_block is not None and target_block.kind != "cli-dl":
            return False
        result = translate_cli_dl(
            translator,
            source_path=source_path,
            target_rel=target_rel,
            old_raw=old_block.raw if old_block else "",
            new_raw=new_block.raw,
            target_raw=target_block.raw if target_block else "",
            glossary=glossary,
        )
        if result is None:
            return False
        replacements[new_idx] = result[0]
        cli_translated += result[1]
        return True

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag == "delete":
            continue
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            for offset in range(j2 - j1):
                old_idx = i1 + offset
                new_idx = j1 + offset
                if old_idx >= len(target_blocks):
                    return None
                if handle_cli(old_idx, new_idx):
                    continue
                payload_blocks.append(
                    {
                        "id": f"b{new_idx}",
                        "old_source": old_source_blocks[old_idx].raw,
                        "new_source": new_source_blocks[new_idx].raw,
                        "old_target": target_blocks[old_idx].raw,
                    }
                )
                replacements[new_idx] = ""
        elif tag == "insert":
            for new_idx in range(j1, j2):
                if handle_cli(None, new_idx):
                    continue
                payload_blocks.append(
                    {
                        "id": f"b{new_idx}",
                        "old_source": "",
                        "new_source": new_source_blocks[new_idx].raw,
                        "old_target": "",
                    }
                )
                replacements[new_idx] = ""
        else:
            return None
    if not payload_blocks and not replacements:
        return target_section.body_raw, 0

    if payload_blocks:
        payload = {
            "task": "update_blocks",
            "source_path": source_path,
            "target_path": target_rel,
            "glossary": glossary_hits(new_source.body_raw, glossary),
            "blocks": payload_blocks,
        }
        result = translator.translate(payload)
        translated = {item["id"]: item["text"] for item in result.get("blocks", [])}
        if len(translated) != len(payload_blocks):
            raise RuntimeError("模型返回的块数量与请求不一致")
        for new_idx, text in list(replacements.items()):
            if text == "":
                replacements[new_idx] = translated[f"b{new_idx}"]

    body = target_section.body_raw
    lines = body.splitlines(keepends=True)
    insertions: dict[int, str] = {}
    for new_idx in sorted(replacements, reverse=True):
        text = replacements[new_idx]
        if new_idx < len(target_blocks):
            block = target_blocks[new_idx]
            new_text = text if text.endswith("\n") else text + "\n"
            lines[block.start_line:block.end_line] = new_text.splitlines(keepends=True)
        else:
            insertions[new_idx] = text
    for new_idx, text in sorted(insertions.items()):
        new_text = text if text.endswith("\n") else text + "\n"
        if new_idx > 0 and new_idx - 1 < len(target_blocks):
            position = target_blocks[new_idx - 1].end_line
        else:
            position = 0
        lines[position:position] = ["\n"] + new_text.splitlines(keepends=True)
    updated = "".join(lines)
    updated = rewrite_links(updated, target_rel, link_context)
    if BAD_HTML_RE.search(updated):
        raise RuntimeError("译文包含不允许的 HTML")
    return updated, len(payload_blocks) + cli_translated


def translate_section(
    translator: Translator,
    *,
    source_path: str,
    target_rel: str,
    task: SectionTask,
    glossary: dict,
    link_context: LinkContext,
) -> dict:
    new_source = task.source
    old_source = task.old_source
    target = task.target
    if (
        old_source is not None
        and target is not None
        and task.state
        and task.state.get("blocks")
    ):
        block_result = translate_blocks(
            translator,
            source_path=source_path,
            target_rel=target_rel,
            old_source=old_source,
            new_source=new_source,
            target_section=target,
            glossary=glossary,
            link_context=link_context,
        )
        if block_result is not None:
            body, changed_blocks = block_result
            return {"body": body, "heading": None, "changed_blocks": changed_blocks, "mode": "blocks"}

    if target is None:
        payload = {
            "task": "new_section",
            "source_path": source_path,
            "target_path": target_rel,
            "source_heading": new_source.heading_text,
            "new_source": new_source.raw,
            "glossary": glossary_hits(new_source.raw, glossary),
        }
        result = translator.translate(payload)
        body = rewrite_links(result.get("body", ""), target_rel, link_context)
        if BAD_HTML_RE.search(body):
            raise RuntimeError("译文包含不允许的 HTML")
        return {
            "body": body,
            "heading": result.get("heading"),
            "changed_blocks": 1,
            "mode": "new_section",
        }

    payload = {
        "task": "update_section",
        "source_path": source_path,
        "target_path": target_rel,
        "source_heading": new_source.heading_text,
        "old_source": old_source.raw if old_source else "",
        "new_source": new_source.raw,
        "old_target": target.raw,
        "glossary": glossary_hits(new_source.raw, glossary),
    }
    result = translator.translate(payload)
    body = result.get("body", "")
    body = rewrite_links(body, target_rel, link_context)
    if BAD_HTML_RE.search(body):
        raise RuntimeError("译文包含不允许的 HTML")
    return {
        "body": body,
        "heading": result.get("heading"),
        "changed_blocks": 1,
        "mode": "section",
    }


def new_heading(plan: PagePlan, task: SectionTask, translated_heading: str | None) -> str:
    source = task.source
    if plan.kind in {"cli", "cli-index"}:
        level = 1 if source.level <= 2 else 2
        text = source.heading_text.strip()
        return f"{'#' * level} {text}\n"
    if plan.kind == "settings":
        level = max(1, source.level - 1)
        text = source.heading_text.strip()
        return f"{'#' * level} {text}\n"
    level = source.level
    text = (translated_heading or source.heading_text).strip()
    anchor = (
        f" {{#{source.key}}}"
        if source.key and not re.search(r"\{#|{:\s*#", text)
        else ""
    )
    return f"{'#' * level} {text}{anchor}\n"


def update_state_entry(entry: dict, section: Section, target_raw: str, target: Section | None, source_ref: str | None) -> dict:
    entry = dict(entry or {})
    entry.update(
        {
            "key": section.key,
            "source_level": section.level,
            "target_level": target.level if target else entry.get("target_level", section.level),
            "target_key": target.key if target else entry.get("target_key"),
            "source_semantic_hash": section.semantic_hash,
            "target_raw_hash": sha256_text(target_raw),
            "status": "translated",
            "translated_at_ref": source_ref,
            "manual_drift": False,
        }
    )
    return entry


def rebuild_page(
    plan: PagePlan,
    task: PageTask,
    updates: dict[int, dict],
    state_entries: list[dict] | None = None,
    drop_unused: bool = False,
) -> str:
    """按 source 顺序重组目标页；未变化章节原样复用。"""
    assert task.target_text is not None or task.is_new_page
    if task.is_new_page:
        return ""

    target_doc = task.target_doc
    assert target_doc is not None
    pairs = align_plan(plan, target_doc, state_entries)
    used_ordinals: set[int] = set()
    pieces: list[str] = [target_doc.front_matter_raw, target_doc.preamble_raw]
    for index, pair in enumerate(pairs):
        target = pair.target
        if target is not None:
            used_ordinals.add(target.ordinal)
        update = updates.get(index)
        if update is not None:
            heading_raw = target.heading_raw if target else new_heading(plan, SectionTask(pair.source, None, None, None), update.get("heading"))
            if target is not None and update.get("heading"):
                level = target.level
                anchor = f" {{#{target.key}}}" if target.anchor else ""
                heading_raw = f"{'#' * level} {update['heading'].strip()}{anchor}\n"
            body = update.get("body", "")
            if not body.endswith("\n"):
                body += "\n"
            pieces.append(heading_raw)
            has_more = index < len(pairs) - 1
            if has_more and not body.endswith("\n\n"):
                pieces.append(body + "\n")
            else:
                pieces.append(body)
        elif target is not None:
            pieces.append(target.raw)
    if not drop_unused:
        for target in target_doc.sections:
            if target.ordinal not in used_ordinals:
                pieces.append(target.raw)
    return "".join(pieces)


def translate_page(
    plan: PagePlan,
    task: PageTask,
    translator: Translator,
    glossary: dict,
    link_context: LinkContext,
    state: dict,
    source_ref: str | None,
    config: dict,
    *,
    allow_drift: bool,
) -> tuple[str | None, int]:
    if task.is_new_page:
        source_all = "\n".join(section.raw for section in plan.sections)
        payload = {
            "task": "new_page",
            "source_path": plan.source_rel,
            "target_path": task.target_rel,
            "source_title": plan.sections[0].heading_text if plan.sections else "",
            "new_source": source_all,
            "glossary": glossary_hits(source_all, glossary),
        }
        result = translator.translate(payload)
        front_matter = result.get("front_matter") or {}
        for key in front_matter_keys(config, task.target_rel):
            front_matter.setdefault(key, "" if key != "description" else "待补充的中文描述，长度需要足够通过质量门禁检查。")
        fm = yaml.safe_dump(front_matter, allow_unicode=True, sort_keys=False).strip()
        body = result.get("body", "")
        body = rewrite_links(body, task.target_rel, link_context)
        if BAD_HTML_RE.search(body):
            raise RuntimeError("译文包含不允许的 HTML")
        content = f"---\n{fm}\n---\n\n{body.lstrip()}"
        if not content.endswith("\n"):
            content += "\n"
        state.setdefault("pages", {})[task.target_rel] = {
            "source": plan.source_rel,
            "source_ref": source_ref,
            "target_kind": plan.kind,
            "sections": [
                {
                    "key": section.key,
                    "source_level": section.level,
                    "target_level": section.level,
                    "target_key": section.key,
                    "source_semantic_hash": section.semantic_hash,
                    "target_raw_hash": None,
                    "status": "translated",
                    "blocks": [],
                    "manual_drift": False,
                }
                for section in plan.sections
            ],
        }
        return content, sum(len(section.raw) for section in plan.sections)

    page_state = state.setdefault("pages", {}).setdefault(
        task.target_rel,
        {"source": plan.source_rel, "source_ref": source_ref, "target_kind": plan.kind, "sections": []},
    )
    state_sections = page_state.setdefault("sections", [])
    pairs = align_plan(plan, task.target_doc, state_sections)
    while len(state_sections) < len(pairs):
        state_sections.append(
            {
                "key": "",
                "source_semantic_hash": None,
                "target_raw_hash": None,
                "blocks": [],
            }
        )
    updates: dict[int, dict] = {}
    changed_chars = 0
    for index, section_task in enumerate(task.sections):
        pair_index = next(
            (idx for idx, pair in enumerate(pairs) if pair.source.ordinal == section_task.source.ordinal),
            None,
        )
        if pair_index is None:
            continue
        if section_task.drift and not allow_drift:
            print(
                f"  ! 跳过人工修改漂移：{task.target_rel}#{section_task.source.key}",
                file=sys.stderr,
            )
            continue
        result = translate_section(
            translator,
            source_path=plan.source_rel,
            target_rel=task.target_rel,
            task=section_task,
            glossary=glossary,
            link_context=link_context,
        )
        updates[pair_index] = result
        changed_chars += len(result.get("body", ""))
        target_section = pairs[pair_index].target
        new_raw = new_heading(plan, section_task, result.get("heading")) + result.get("body", "")
        if target_section is not None and not result.get("heading"):
            new_raw = target_section.heading_raw + result.get("body", "")
        state_sections[pair_index] = update_state_entry(
            state_sections[pair_index] if pair_index < len(state_sections) else None,
            section_task.source,
            new_raw,
            target_section,
            source_ref,
        )
    content = rebuild_page(
        plan,
        task,
        updates,
        state_sections,
        drop_unused=bool(page_state.get("drop_unused")),
    )
    # 以最终页面为准刷新状态哈希，避免 rebuild 的章节间空行造成假漂移。
    final_doc = parse_document(content)
    for index, pair in enumerate(align_plan(plan, final_doc, state_sections)):
        if index >= len(state_sections) or pair.target is None:
            continue
        state_sections[index]["target_level"] = pair.target.level
        state_sections[index]["target_key"] = pair.target.key
        state_sections[index]["target_raw_hash"] = pair.target.raw_hash
    page_state["source_ref"] = source_ref
    return content, changed_chars


def write_memory(memory: dict, tasks: list[PageTask]) -> None:
    entries = memory.setdefault("entries", {})
    for task in tasks:
        for item in task.sections:
            for block in split_blocks(item.source.body_raw):
                entries.setdefault(block.semantic_hash, {"source": normalize_code(block.raw), "target": None})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="sync-map.yml")
    parser.add_argument("--source-dir", default="source")
    parser.add_argument("--docs-dir", default="docs")
    parser.add_argument("--state", default=".translate/state.json")
    parser.add_argument("--memory", default=".translate/memory.json")
    parser.add_argument("--glossary", default="glossary.yml")
    parser.add_argument("--upstream-state", default=".upstream/state.json")
    parser.add_argument(
        "--base-ref",
        default=None,
        help="用于读取旧 source 的 git ref；默认取 .upstream/state.json 的 local_base_commit，否则 HEAD",
    )
    parser.add_argument("--files", nargs="*", default=None, help="只处理这些 source 相对路径")
    parser.add_argument("--targets", nargs="*", default=None, help="只处理匹配这些 docs 相对路径的目标页")
    parser.add_argument("--seed", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--mock", action="store_true", help="测试用伪翻译，不调用模型")
    parser.add_argument("--allow-drift", action="store_true")
    parser.add_argument("--model", default=os.getenv("TRANSLATE_MODEL", "sonnet"))
    parser.add_argument("--max-budget-usd", type=float, default=None)
    parser.add_argument("--json", default=None, help="dry-run 报告输出路径")
    args = parser.parse_args(argv)

    if not (args.seed or args.dry_run or args.execute):
        args.dry_run = True

    config = load_config(Path(args.config))
    source_dir = Path(args.source_dir)
    docs_dir = Path(args.docs_dir)
    state_path = Path(args.state)
    memory_path = Path(args.memory)
    glossary = yaml.safe_load(Path(args.glossary).read_text(encoding="utf-8")) or {}
    upstream_state = load_json(Path(args.upstream_state), {})
    source_ref = upstream_state.get("ref")
    base_ref = args.base_ref or upstream_state.get("local_base_commit") or "HEAD"

    if args.seed:
        pages = seed_state(config, source_dir, docs_dir, state_path, source_ref)
        print(f"已建立翻译基线：{pages} 个页面 -> {state_path}")
        return 0

    state = load_json(state_path, empty_translate_state())
    memory = load_json(memory_path, empty_memory())
    cli_doc = parse_document((source_dir / "reference/cli.md").read_text(encoding="utf-8")) if (source_dir / "reference/cli.md").exists() else None
    settings_doc = parse_document((source_dir / "reference/settings.md").read_text(encoding="utf-8")) if (source_dir / "reference/settings.md").exists() else None
    link_context = build_link_context(cli_doc, settings_doc, config)

    tasks = build_page_tasks(
        config, source_dir, docs_dir, state, base_ref, args.files, args.targets
    )
    stats = summarize(tasks)
    print(f"旧 source 基准: {base_ref}")
    print(
        f"待处理页面 {stats.pages}，章节 {stats.sections}，块 {stats.blocks}，"
        f"约 {stats.chars} 字符"
    )
    for task in tasks:
        print(f"  [{task.plan.kind}] {task.plan.source_rel} -> {task.target_rel}（{len(task.sections)} 节）")

    if args.dry_run and not args.execute:
        if args.json:
            path = Path(args.json)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps(
                    {
                        "pages": [
                            {
                                "source": task.plan.source_rel,
                                "target": task.target_rel,
                                "kind": task.plan.kind,
                                "sections": [item.source.key for item in task.sections],
                            }
                            for task in tasks
                        ],
                        "stats": stats.__dict__,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
        print("dry-run：未调用模型、未写入文件")
        return 0

    translator: Translator
    if args.mock:
        translator = MockTranslator()
    else:
        translator = ClaudeTranslator(model=args.model, max_budget_usd=args.max_budget_usd)

    failed = 0
    for task in tasks:
        print(f"翻译 {task.target_rel} ...")
        try:
            content, changed = translate_page(
                task.plan,
                task,
                translator,
                glossary,
                link_context,
                state,
                source_ref,
                config,
                allow_drift=args.allow_drift,
            )
            if content is not None:
                target_path = docs_dir / task.target_rel
                target_path.parent.mkdir(parents=True, exist_ok=True)
                target_path.write_text(content, encoding="utf-8")
                print(f"  写入 {task.target_rel}（{changed} 字符）")
        except Exception as exc:  # 单页失败不影响其它页
            failed += 1
            print(f"  失败：{exc}", file=sys.stderr)

    state["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    state["source_ref"] = source_ref
    save_json_atomic(state_path, state)
    write_memory(memory, tasks)
    save_json_atomic(memory_path, memory)

    if failed:
        print(f"{failed} 个页面翻译失败", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
