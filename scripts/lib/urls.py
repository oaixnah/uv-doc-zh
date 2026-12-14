"""docs 路径 → 站点 URL 映射，以及 sitemap 解析。"""

from __future__ import annotations

import posixpath
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import yaml

SITEMAP_NS = {"sitemap": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def normalize_site_url(site_url: str) -> str:
    return site_url.rstrip("/") + "/"


def docs_path_to_urls(
    docs_rel: str,
    site_url: str,
    *,
    front_matter: dict | None = None,
) -> list[str]:
    """返回 docs 相对路径对应的候选 URL（通常 1 个，博客可能是 1 个）。"""
    base = normalize_site_url(site_url)
    front_matter = front_matter or {}

    if docs_rel.startswith("blog/posts/"):
        slug = front_matter.get("slug")
        date_value = front_matter.get("date")
        if slug and date_value:
            if isinstance(date_value, str):
                try:
                    parsed = date.fromisoformat(date_value)
                except ValueError:
                    parsed = None
            elif isinstance(date_value, date) or hasattr(date_value, "year"):
                parsed = date_value
            else:
                parsed = None
            if parsed:
                return [
                    f"{base}blog/{parsed.year:04d}/{parsed.month:02d}/{parsed.day:02d}/{slug}/"
                ]
        stem = Path(docs_rel).stem
        return [f"{base}blog/{stem}/"]

    if docs_rel == "index.md":
        return [base]
    if docs_rel.endswith("/index.md"):
        directory = posixpath.dirname(docs_rel)
        return [f"{base}{directory}/"]
    stem = docs_rel[:-3] if docs_rel.endswith(".md") else docs_rel
    return [f"{base}{stem}/"]


def read_front_matter(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    lines = text.splitlines()
    try:
        end = next(idx for idx in range(1, len(lines)) if lines[idx].strip() in {"---", "..."})
    except StopIteration:
        return {}
    try:
        data = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError:
        return {}
    return data if isinstance(data, dict) else {}


def parse_sitemap(path: Path) -> set[str]:
    tree = ET.parse(path)
    root = tree.getroot()
    return {
        loc.text.strip()
        for loc in root.findall("sitemap:url/sitemap:loc", SITEMAP_NS)
        if loc.text
    }


def changed_docs_to_urls(
    docs_root: Path,
    changed_paths: list[str],
    sitemap_urls: set[str],
    site_url: str,
) -> tuple[list[str], list[str]]:
    """把 git diff 得到的 docs 路径映射为 sitemap 中的 URL。

    Returns: (matched_urls, warnings)
    """
    urls: list[str] = []
    warnings: list[str] = []
    for path in changed_paths:
        if not path.endswith(".md"):
            continue
        rel = path.removeprefix("docs/")
        front_matter = read_front_matter(docs_root / rel)
        candidates = docs_path_to_urls(rel, site_url, front_matter=front_matter)
        matched = [url for url in candidates if url in sitemap_urls]
        if not matched:
            warnings.append(f"未在 sitemap 中找到 {rel} 对应 URL: {candidates}")
            continue
        urls.extend(matched)
    seen: set[str] = set()
    unique = [url for url in urls if not (url in seen or seen.add(url))]
    return unique, warnings
