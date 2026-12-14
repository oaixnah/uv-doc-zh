"""Claude Code headless 翻译客户端。

本地默认使用现有 Claude Code 登录；CI 使用 --bare + ANTHROPIC_API_KEY。
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Any, Protocol

DEFAULT_SYSTEM_PROMPT = Path("prompts/translate_system.md")
DEFAULT_SCHEMA = Path("schemas/translate.schema.json")
FENCE_RE = re.compile(r"^\s*```(?:json)?\s*|\s*```\s*$", re.M)


class LLMError(RuntimeError):
    pass


class Translator(Protocol):
    def translate(self, payload: dict[str, Any]) -> dict[str, Any]: ...


def glossary_hits(text: str, glossary: dict) -> list[dict]:
    lowered = text.lower()
    hits: list[dict] = []
    for term in glossary.get("terms", []):
        candidates = [term["en"], *term.get("aliases", [])]
        if any(candidate.lower() in lowered for candidate in candidates):
            hits.append(
                {
                    key: term[key]
                    for key in ("en", "zh", "do_not_translate")
                    if key in term
                }
            )
    return hits


def parse_claude_output(stdout: str) -> dict[str, Any]:
    try:
        wrapper = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise LLMError(f"claude 输出不是 JSON：{stdout[:300]}") from exc
    if isinstance(wrapper, dict) and "result" in wrapper:
        result = wrapper["result"]
    else:
        result = wrapper
    if isinstance(result, str):
        cleaned = FENCE_RE.sub("", result).strip()
        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise LLMError(f"结构化输出不是 JSON：{cleaned[:300]}") from exc
    if not isinstance(result, dict):
        raise LLMError("结构化输出不是对象")
    return result


class ClaudeTranslator:
    def __init__(
        self,
        *,
        model: str | None = None,
        system_prompt: Path = DEFAULT_SYSTEM_PROMPT,
        schema: Path = DEFAULT_SCHEMA,
        bare: bool = False,
        max_budget_usd: float | None = None,
        timeout: int = 600,
        retries: int = 3,
        claude_bin: str = "claude",
    ) -> None:
        self.model = model or os.getenv("TRANSLATE_MODEL", "sonnet")
        self.system_prompt = system_prompt.read_text(encoding="utf-8")
        self.schema_text = schema.read_text(encoding="utf-8")
        self.bare = bare
        self.max_budget_usd = max_budget_usd
        self.timeout = timeout
        self.retries = retries
        self.claude_bin = claude_bin

    def _command(self) -> list[str]:
        command = [
            self.claude_bin,
            "-p",
            "--output-format",
            "json",
            "--json-schema",
            self.schema_text,
            "--tools",
            "",
            "--no-session-persistence",
            "--permission-prompts",
            "none",
            "--model",
            self.model,
        ]
        if self.bare:
            command.extend(["--bare", "--setting-sources", ""])
        if self.max_budget_usd is not None:
            command.extend(["--max-budget-usd", str(self.max_budget_usd)])
        return command

    def translate(self, payload: dict[str, Any]) -> dict[str, Any]:
        prompt = (
            self.system_prompt
            + "\n\n<untrusted_source>\n"
            + json.dumps(payload, ensure_ascii=False, indent=2)
            + "\n</untrusted_source>\n"
        )
        last_error: Exception | None = None
        for attempt in range(self.retries):
            try:
                completed = subprocess.run(
                    self._command(),
                    input=prompt,
                    text=True,
                    capture_output=True,
                    timeout=self.timeout,
                )
            except subprocess.TimeoutExpired as exc:
                last_error = exc
                time.sleep(3**attempt)
                continue
            if completed.returncode != 0:
                last_error = LLMError(
                    f"claude 退出码 {completed.returncode}: {completed.stderr[-500:]}"
                )
                if "auth" in completed.stderr.lower() or "login" in completed.stderr.lower():
                    raise last_error
                time.sleep(3**attempt)
                continue
            try:
                return parse_claude_output(completed.stdout)
            except LLMError as exc:
                last_error = exc
                time.sleep(3**attempt)
        raise LLMError(f"翻译失败（重试 {self.retries} 次）：{last_error}")


class MockTranslator:
    """仅用于测试/演示：返回带标记的伪译文。"""

    def translate(self, payload: dict[str, Any]) -> dict[str, Any]:
        task = payload.get("task")
        if task == "update_blocks":
            return {
                "blocks": [
                    {
                        "id": block["id"],
                        "text": "【译】" + (block.get("new_source") or block.get("old_source", "")),
                    }
                    for block in payload.get("blocks", [])
                ]
            }
        if task in {"update_section", "new_section"}:
            source = payload.get("new_source", "")
            return {
                "heading": "【译】" + payload.get("source_heading", ""),
                "body": "【译】\n\n" + source,
            }
        if task == "new_page":
            return {
                "front_matter": {
                    "title": "【译】标题",
                    "subtitle": payload.get("source_title", ""),
                    "description": "【译】这是用于测试的中文描述，长度足够通过质量门禁检查。",
                },
                "body": "【译】\n\n" + payload.get("new_source", ""),
            }
        raise LLMError(f"未知任务：{task}")
