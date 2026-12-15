"""仓库上下文：定位仓库根与脚本目录，不修改进程 cwd。"""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RepoContext:
    root: Path
    scripts_dir: Path
    python: str
    launch_dir: Path

    def script(self, name: str) -> Path:
        return self.scripts_dir / name

    def resolve_path(self, value: str | Path) -> Path:
        path = Path(value).expanduser()
        if path.is_absolute():
            return path
        return (self.launch_dir / path).resolve()

    @classmethod
    def discover(cls, root: Path | None = None) -> "RepoContext":
        candidate = (root or Path(__file__).resolve().parents[2]).resolve()
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"],
                cwd=candidate,
                capture_output=True,
                text=True,
                check=True,
            )
            git_root = Path(result.stdout.strip()).resolve()
            if git_root.exists():
                candidate = git_root
        except (OSError, subprocess.CalledProcessError):
            pass
        return cls(
            root=candidate,
            scripts_dir=candidate / "scripts",
            python=sys.executable,
            launch_dir=Path.cwd(),
        )
