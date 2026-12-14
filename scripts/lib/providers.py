"""上游文档来源：GitHub tarball 与 cargo 生成文件。"""

from __future__ import annotations

import io
import os
import posixpath
import tarfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

import requests

GITHUB_API = "https://api.github.com"
GITHUB_WEB = "https://github.com"
CODELOAD = "https://codeload.github.com"
MAX_FILE_BYTES = 4 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024


class ProviderError(RuntimeError):
    pass


@dataclass
class ResolvedRef:
    requested: str
    tag: str
    commit: str | None = None
    fetch_ref: str = ""


def _session(session: requests.Session | None) -> requests.Session:
    return session or requests.Session()


def _auth_headers() -> dict[str, str]:
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _api_commit(http: requests.Session, repo: str, ref: str, timeout: int) -> str | None:
    if not os.getenv("GITHUB_TOKEN"):
        return None
    try:
        response = http.get(
            f"{GITHUB_API}/repos/{repo}/commits/{ref}",
            timeout=timeout,
            headers=_auth_headers(),
        )
        if response.status_code == 200:
            return response.json().get("sha")
    except requests.RequestException:
        return None
    return None


def _latest_tag(http: requests.Session, repo: str, timeout: int) -> str:
    if os.getenv("GITHUB_TOKEN"):
        try:
            response = http.get(
                f"{GITHUB_API}/repos/{repo}/releases/latest",
                timeout=timeout,
                headers=_auth_headers(),
            )
            if response.status_code == 200:
                return response.json()["tag_name"]
        except (requests.RequestException, KeyError):
            pass
    response = http.get(
        f"{GITHUB_WEB}/{repo}/releases/latest",
        timeout=timeout,
        allow_redirects=False,
    )
    location = response.headers.get("location", "")
    tag = location.rstrip("/").rsplit("/", 1)[-1]
    if response.status_code in {301, 302, 307, 308} and tag:
        return tag
    raise ProviderError(
        f"无法解析最新 release（HTTP {response.status_code}）；"
        "可设置 GITHUB_TOKEN 或显式传入 --ref"
    )


def resolve_ref(
    repo: str,
    ref: str = "latest",
    *,
    session: requests.Session | None = None,
    timeout: int = 30,
) -> ResolvedRef:
    http = _session(session)
    if ref == "latest":
        tag = _latest_tag(http, repo, timeout)
    else:
        tag = ref
    commit = _api_commit(http, repo, tag, timeout)
    return ResolvedRef(requested=ref, tag=tag, commit=commit, fetch_ref=commit or tag)


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text if text.endswith("\n") else text + "\n"


def _safe_doc_path(name: str) -> str | None:
    """只接受 <prefix>/docs/**/*.md，返回 docs/ 之后的相对路径。"""
    pure = PurePosixPath(name)
    if pure.is_absolute() or ".." in pure.parts:
        return None
    parts = pure.parts
    if "docs" not in parts:
        return None
    idx = parts.index("docs")
    rel_parts = parts[idx + 1 :]
    if not rel_parts or not rel_parts[-1].endswith(".md"):
        return None
    rel = posixpath.join(*rel_parts)
    if rel.startswith(".") or "/." in rel:
        return None
    return rel


def _fetch_tarball(
    repo: str,
    fetch_ref: str,
    *,
    http: requests.Session,
    timeout: int,
) -> bytes:
    candidates = [
        f"{CODELOAD}/{repo}/tar.gz/refs/tags/{fetch_ref}",
        f"{CODELOAD}/{repo}/tar.gz/{fetch_ref}",
    ]
    last_status = None
    for url in candidates:
        response = http.get(url, timeout=timeout)
        last_status = response.status_code
        if response.status_code == 200:
            return response.content
    raise ProviderError(f"无法下载上游 tarball（{fetch_ref}），HTTP {last_status}")


def download_docs(
    repo: str,
    ref: str,
    *,
    session: requests.Session | None = None,
    timeout: int = 120,
) -> dict[str, str]:
    """下载 tarball 并只在内存中提取 docs/**/*.md。ref 可以是 tag/commit/分支。"""
    http = _session(session)
    content = _fetch_tarball(repo, ref, http=http, timeout=timeout)
    docs: dict[str, str] = {}
    total = 0
    try:
        archive = tarfile.open(fileobj=io.BytesIO(content), mode="r:gz")
    except tarfile.TarError as exc:
        raise ProviderError(f"无法解析上游 tarball: {exc}") from exc
    with archive:
        for member in archive:
            if not member.isfile():
                continue
            rel = _safe_doc_path(member.name)
            if rel is None:
                continue
            if member.size > MAX_FILE_BYTES:
                raise ProviderError(f"上游文件过大: {member.name}")
            total += member.size
            if total > MAX_TOTAL_BYTES:
                raise ProviderError("上游 docs 总体积超过限制")
            handle = archive.extractfile(member)
            if handle is None:
                continue
            text = handle.read().decode("utf-8")
            docs[rel] = normalize_text(text)
    return docs


def load_generated_dir(
    generated_dir: Path,
    config: dict,
) -> tuple[dict[str, str], list[str]]:
    """读取 cargo 生成文件；返回 (docs 相对路径 -> 文本, warnings)。"""
    warnings: list[str] = []
    files = config.get("providers", {}).get("generated", {}).get("files", {})
    generated: dict[str, str] = {}
    if not generated_dir.exists():
        return generated, [f"生成文件目录不存在: {generated_dir}"]
    for rel in files.values():
        path = generated_dir / rel
        if not path.exists():
            warnings.append(f"缺少生成文件: {rel}")
            continue
        generated[rel] = normalize_text(path.read_text(encoding="utf-8"))
    return generated, warnings


def expand_snippets(
    docs: dict[str, str],
    generated: dict[str, str],
    config: dict,
) -> list[str]:
    """把 --8<-- include 展开为生成文件内容；返回 warnings。"""
    warnings: list[str] = []
    for snippet in config.get("snippets", []):
        source_rel = snippet["source"]
        include = snippet["include"]
        replacement_rel = snippet["replace_with"]
        if source_rel not in docs:
            continue
        replacement = generated.get(replacement_rel)
        if replacement is None:
            if "--8<--" in docs[source_rel]:
                warnings.append(
                    f"{source_rel} 包含 snippet {include!r}，但缺少 {replacement_rel}，保留原样"
                )
            continue
        include_line = include.strip()
        lines = docs[source_rel].splitlines()
        replaced = False
        for idx, line in enumerate(lines):
            if line.strip() == include_line:
                lines[idx : idx + 1] = replacement.rstrip("\n").splitlines()
                replaced = True
                break
        if replaced:
            docs[source_rel] = normalize_text("\n".join(lines))
        elif "--8<--" in docs[source_rel]:
            warnings.append(f"{source_rel} 未找到 snippet 行 {include!r}")
    return warnings
