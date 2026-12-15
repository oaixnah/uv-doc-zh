"""状态文件读写（原子写入、schema 版本）。"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

UPSTREAM_SCHEMA_VERSION = 1
TRANSLATE_SCHEMA_VERSION = 1


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def save_json_atomic(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=False)
            handle.write("\n")
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def empty_upstream_state() -> dict:
    return {
        "schema_version": UPSTREAM_SCHEMA_VERSION,
        "ref": None,
        "commit": None,
        "resolved_at": None,
        "normalization": {
            "line_endings": "lf",
            "trailing_newline": True,
            "snippets": "expanded-v1",
        },
        "providers": {},
        "files": {},
        "excluded": {},
        "source_only": [],
        "warnings": [],
    }


def empty_translate_state() -> dict:
    return {
        "schema_version": TRANSLATE_SCHEMA_VERSION,
        "prompt_version": 1,
        "glossary_version": 1,
        "updated_at": None,
        "pages": {},
    }


def empty_memory() -> dict:
    return {"schema_version": 1, "entries": {}}
