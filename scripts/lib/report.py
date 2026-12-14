"""同步报告：文件级与章节级差异。"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from .mapping import PagePlan, classify_source, plans_for_source
from .sections import Document, Section, parse_cli_dl, parse_document


@dataclass
class SectionChange:
    key: str
    status: str  # added | removed | modified | unchanged
    source_level: int | None = None
    old_semantic_hash: str | None = None
    new_semantic_hash: str | None = None
    blocks_added: int = 0
    blocks_removed: int = 0
    blocks_modified: int = 0


@dataclass
class FileChange:
    source_rel: str
    status: str  # added | removed | modified | unchanged
    provider: str = "github"
    source_hash_before: str | None = None
    source_hash_after: str | None = None
    docs_pages: list[str] = field(default_factory=list)
    sections: list[SectionChange] = field(default_factory=list)
    cli_commands: dict[str, dict[str, Any]] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def _keyed(sections: list[Section]) -> dict[str, list[Section]]:
    result: dict[str, list[Section]] = defaultdict(list)
    for section in sections:
        result[section.key].append(section)
    return result


def compare_sections(old_doc: Document, new_doc: Document) -> list[SectionChange]:
    old_map = _keyed(old_doc.sections)
    new_map = _keyed(new_doc.sections)
    changes: list[SectionChange] = []
    for key in sorted(set(old_map) | set(new_map)):
        old_list = old_map.get(key, [])
        new_list = new_map.get(key, [])
        for idx in range(max(len(old_list), len(new_list))):
            old = old_list[idx] if idx < len(old_list) else None
            new = new_list[idx] if idx < len(new_list) else None
            if old is None and new is not None:
                changes.append(SectionChange(key, "added", new.level, new_semantic_hash=new.semantic_hash))
            elif new is None and old is not None:
                changes.append(SectionChange(key, "removed", old.level, old_semantic_hash=old.semantic_hash))
            elif old is not None and new is not None:
                if old.semantic_hash == new.semantic_hash:
                    changes.append(
                        SectionChange(
                            key,
                            "unchanged",
                            new.level,
                            old.semantic_hash,
                            new.semantic_hash,
                        )
                    )
                else:
                    changes.append(
                        SectionChange(
                            key,
                            "modified",
                            new.level,
                            old.semantic_hash,
                            new.semantic_hash,
                            blocks_modified=1,
                        )
                    )
    return changes


def _cli_option_changes(old_doc: Document, new_doc: Document) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    old_map = {section.key: section for section in old_doc.sections if section.level == 2}
    new_map = {section.key: section for section in new_doc.sections if section.level == 2}
    for key in set(old_map) | set(new_map):
        old_section = old_map.get(key)
        new_section = new_map.get(key)
        old_entries: dict[str, str] = {}
        new_entries: dict[str, str] = {}
        if old_section:
            for block in old_section.blocks():
                if block.kind == "cli-dl":
                    for entry in parse_cli_dl(block.raw):
                        old_entries[entry.entry_id] = entry.semantic_hash
        if new_section:
            for block in new_section.blocks():
                if block.kind == "cli-dl":
                    for entry in parse_cli_dl(block.raw):
                        new_entries[entry.entry_id] = entry.semantic_hash
        added = sorted(set(new_entries) - set(old_entries))
        removed = sorted(set(old_entries) - set(new_entries))
        modified = sorted(
            entry_id
            for entry_id in set(old_entries) & set(new_entries)
            if old_entries[entry_id] != new_entries[entry_id]
        )
        if added or removed or modified:
            result[key] = {
                "options_added": added,
                "options_removed": removed,
                "options_modified": modified,
            }
    return result


def build_report(
    old_docs: dict[str, str],
    new_docs: dict[str, str],
    config: dict,
    *,
    ref: str,
    commit: str,
    requested: str = "latest",
    generated_pending: bool = False,
) -> dict:
    files: dict[str, dict] = {}
    summary: dict[str, int] = defaultdict(int)
    warnings: list[str] = []

    for source_rel in sorted(set(old_docs) | set(new_docs)):
        kind = classify_source(source_rel, config)
        if kind == "excluded":
            continue
        old_text = old_docs.get(source_rel)
        new_text = new_docs.get(source_rel)
        if old_text is None:
            status = "added"
        elif new_text is None:
            status = "removed"
        elif old_text == new_text:
            status = "unchanged"
        else:
            status = "modified"

        change = FileChange(
            source_rel=source_rel,
            status=status,
            source_hash_before=_sha(old_text),
            source_hash_after=_sha(new_text),
        )
        if new_text is not None:
            new_doc = parse_document(new_text)
            plans = plans_for_source(source_rel, new_doc, config)
            change.docs_pages = [plan.target_rel for plan in plans if plan.target_rel]
            if status == "modified" and old_text is not None:
                old_doc = parse_document(old_text)
                change.sections = [
                    item for item in compare_sections(old_doc, new_doc) if item.status != "unchanged"
                ]
                if kind == "cli":
                    change.cli_commands = _cli_option_changes(old_doc, new_doc)
                    change.provider = "generated"
            if kind == "environment":
                change.provider = "generated"
        elif old_text is not None:
            old_doc = parse_document(old_text)
            change.docs_pages = [
                plan.target_rel for plan in plans_for_source(source_rel, old_doc, config) if plan.target_rel
            ]

        summary[status] += 1
        files[source_rel] = {
            "status": change.status,
            "provider": change.provider,
            "source_hash_before": change.source_hash_before,
            "source_hash_after": change.source_hash_after,
            "docs_pages": change.docs_pages,
            "sections": [
                {
                    "key": item.key,
                    "status": item.status,
                    "source_level": item.source_level,
                    "blocks_modified": item.blocks_modified,
                }
                for item in change.sections
            ],
            "cli_commands": change.cli_commands,
        }

    if generated_pending:
        warnings.append(
            "未提供 cargo 生成的 reference 文件（--generated-dir），cli/settings/environment 保持现状"
        )

    return {
        "schema_version": 1,
        "ref": {"requested": requested, "tag": ref, "commit": commit, "is_release": requested == "latest"},
        "summary": {
            "changed": summary.get("modified", 0),
            "added": summary.get("added", 0),
            "removed": summary.get("removed", 0),
            "unchanged": summary.get("unchanged", 0),
            "files": len(files),
        },
        "files": files,
        "warnings": warnings,
    }


def _sha(text: str | None) -> str | None:
    if text is None:
        return None
    from .sections import sha256_text

    return sha256_text(text)
