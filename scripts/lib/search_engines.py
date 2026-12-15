"""Bing IndexNow 与 Google Indexing API 推送。"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass

import requests
from google.auth.transport.requests import AuthorizedSession
from google.oauth2 import service_account

LOGGER = logging.getLogger(__name__)
RETRYABLE = {429, 500, 502, 503, 504}


@dataclass
class PushResult:
    sent: int = 0
    failed: int = 0
    skipped: int = 0
    errors: list[str] | None = None

    def __post_init__(self) -> None:
        if self.errors is None:
            self.errors = []


def _chunks(items: list[str], size: int):
    for start in range(0, len(items), size):
        yield items[start : start + size]


def push_bing_now(
    urls: list[str],
    *,
    api_key: str,
    host: str,
    key_location: str,
    chunk_size: int = 500,
    retries: int = 3,
    timeout: int = 30,
    strict: bool = False,
    session: requests.Session | None = None,
) -> PushResult:
    http = session or requests.Session()
    result = PushResult()
    for chunk in _chunks(urls, chunk_size):
        payload = {
            "host": host,
            "key": api_key,
            "keyLocation": key_location,
            "urlList": chunk,
        }
        for attempt in range(retries):
            try:
                response = http.post(
                    "https://api.indexnow.org/IndexNow",
                    headers={"Content-Type": "application/json"},
                    json=payload,
                    timeout=timeout,
                )
            except requests.RequestException as exc:
                if attempt == retries - 1:
                    result.failed += len(chunk)
                    result.errors.append(f"Bing 请求失败: {exc}")
                    break
                time.sleep(3**attempt)
                continue
            if response.status_code in {200, 202}:
                result.sent += len(chunk)
                break
            if response.status_code in RETRYABLE and attempt < retries - 1:
                time.sleep(3**attempt)
                continue
            result.failed += len(chunk)
            result.errors.append(f"Bing HTTP {response.status_code}: {response.text[:200]}")
            break
    if strict and result.failed:
        raise RuntimeError(f"Bing 推送失败 {result.failed} 个 URL")
    return result


def push_google_console(
    urls: list[str],
    *,
    service_account_json: str,
    quota: int = 200,
    retries: int = 3,
    timeout: int = 30,
    strict: bool = False,
) -> PushResult:
    credentials = service_account.Credentials.from_service_account_info(
        json.loads(service_account_json),
        scopes=["https://www.googleapis.com/auth/indexing"],
    )
    http = AuthorizedSession(credentials)
    endpoint = "https://indexing.googleapis.com/v3/urlNotifications:publish"
    result = PushResult()
    for url in urls:
        if result.sent >= quota:
            result.skipped += 1
            continue
        for attempt in range(retries):
            try:
                response = http.post(endpoint, json={"url": url, "type": "URL_UPDATED"}, timeout=timeout)
            except requests.RequestException as exc:
                if attempt == retries - 1:
                    result.failed += 1
                    result.errors.append(f"Google 请求失败 {url}: {exc}")
                    break
                time.sleep(3**attempt)
                continue
            if response.status_code == 200:
                result.sent += 1
                break
            if response.status_code in {401, 403}:
                raise RuntimeError(f"Google 认证失败: HTTP {response.status_code}")
            if response.status_code in RETRYABLE and attempt < retries - 1:
                time.sleep(3**attempt)
                continue
            result.failed += 1
            result.errors.append(f"Google HTTP {response.status_code} {url}: {response.text[:200]}")
            break
    if strict and (result.failed or result.skipped):
        raise RuntimeError(f"Google 推送失败 {result.failed} 个、跳过 {result.skipped} 个 URL")
    return result
