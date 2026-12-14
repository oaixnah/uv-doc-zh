#!/usr/bin/env python3
"""只把本次发布实际变化的页面 URL 推送到 Bing / Google。

用法：
    uv run scripts/push_changed_urls.py --since 0.11.23
    uv run scripts/push_changed_urls.py --all --dry-run

在 CI 中通常在 mkdocs 构建完成后运行，读取 site/sitemap.xml。
"""

from __future__ import annotations

import argparse
import logging
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

from lib.search_engines import push_bing_now, push_google_console
from lib.urls import changed_docs_to_urls, parse_sitemap

LOGGER = logging.getLogger("push_changed_urls")
SITE_URL_RE = re.compile(r"^site_url:\s*(\S+)\s*$", re.M)


def read_site_url(mkdocs_path: Path) -> str:
    text = mkdocs_path.read_text(encoding="utf-8")
    match = SITE_URL_RE.search(text)
    if not match:
        raise SystemExit("mkdocs.yml 中未找到 site_url")
    return match.group(1).strip().strip("'\"")


def git_changed_docs(since: str, docs_dir: Path) -> list[str]:
    tracked = subprocess.run(
        ["git", "diff", "--name-only", since, "--", docs_dir.as_posix()],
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
    return list(
        dict.fromkeys(
            line.strip()
            for line in (tracked + untracked).splitlines()
            if line.strip()
        )
    )


def previous_tag() -> str | None:
    try:
        current = subprocess.run(
            ["git", "describe", "--tags", "--exact-match", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except subprocess.CalledProcessError:
        current = None
    tags = subprocess.run(
        ["git", "tag", "--sort=-v:refname", "--merged", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    versioned = [tag for tag in tags if re.fullmatch(r"\d+\.\d+\.\d+", tag)]
    for tag in versioned:
        if tag != current:
            return tag
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sitemap", default="site/sitemap.xml")
    parser.add_argument("--docs-dir", default="docs")
    parser.add_argument("--mkdocs", default="mkdocs.yml")
    parser.add_argument("--since", default=None, help="上一发布 tag/commit")
    parser.add_argument("--all", action="store_true", help="推送 sitemap 全部 URL")
    parser.add_argument("--max-google", type=int, default=200)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--strict", action="store_true", help="任何失败都非零退出")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(levelname)s %(message)s")
    sitemap_path = Path(args.sitemap)
    if not sitemap_path.exists():
        LOGGER.error("sitemap 不存在：%s（请先构建站点）", sitemap_path)
        return 1
    sitemap_urls = parse_sitemap(sitemap_path)
    site_url = read_site_url(Path(args.mkdocs))

    if args.all:
        urls = sorted(sitemap_urls)
        LOGGER.info("全量模式：%d 个 URL", len(urls))
    else:
        since = args.since or previous_tag()
        if not since:
            LOGGER.error("未找到上一发布 tag，请显式传 --since 或使用 --all")
            return 1
        changed = git_changed_docs(since, Path(args.docs_dir))
        urls, warnings = changed_docs_to_urls(Path(args.docs_dir), changed, sitemap_urls, site_url)
        for warning in warnings:
            LOGGER.warning(warning)
        LOGGER.info("自 %s 以来变化 %d 个文件，映射到 %d 个 URL", since, len(changed), len(urls))

    if not urls:
        LOGGER.info("没有需要推送的 URL")
        return 0
    for url in urls:
        LOGGER.info("  %s", url)
    if args.dry_run:
        LOGGER.info("dry-run：不调用搜索引擎 API")
        return 0

    bing_key = os.getenv("BING_NOW_API_KEY")
    google_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
    failures = 0

    if bing_key:
        host = urlparse(site_url).netloc
        bing = push_bing_now(
            urls,
            api_key=bing_key,
            host=host,
            key_location=f"{site_url.rstrip('/')}/{bing_key}.txt",
            strict=args.strict,
        )
        LOGGER.info("Bing: sent=%d failed=%d", bing.sent, bing.failed)
        failures += bing.failed
    else:
        LOGGER.warning("未设置 BING_NOW_API_KEY，跳过 Bing")

    if google_json:
        google = push_google_console(
            urls,
            service_account_json=google_json,
            quota=args.max_google,
            strict=args.strict,
        )
        LOGGER.info("Google: sent=%d failed=%d skipped=%d", google.sent, google.failed, google.skipped)
        failures += google.failed
    else:
        LOGGER.warning("未设置 GOOGLE_SERVICE_ACCOUNT_JSON，跳过 Google")

    if failures:
        LOGGER.error("%d 个 URL 推送失败", failures)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
