#!/usr/bin/env python3
"""uv-doc-zh 交互式维护 CLI。

用法：
    uv run scripts/uvdoc.py                      # 进入交互菜单
    uv run scripts/uvdoc.py status [--json]      # 状态与待翻译统计
    uv run scripts/uvdoc.py --help               # 子命令帮助
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from uvdoc_app.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
