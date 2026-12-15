"""子进程执行抽象，便于注入 FakeRunner 做测试。"""

from __future__ import annotations

import os
import shlex
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Protocol


@dataclass(frozen=True)
class RunSpec:
    argv: list[str]
    cwd: Path
    env: Mapping[str, str] | None = None
    capture: bool = False
    timeout: float | None = None

    def display(self) -> str:
        return shlex.join(str(part) for part in self.argv)


@dataclass
class RunResult:
    returncode: int
    elapsed: float = 0.0
    stdout: str = ""
    stderr: str = ""


class Runner(Protocol):
    def run(self, spec: RunSpec) -> RunResult: ...


class SubprocessRunner:
    def run(self, spec: RunSpec) -> RunResult:
        env = os.environ.copy()
        if spec.env:
            env.update({str(key): str(value) for key, value in spec.env.items()})
        started = time.monotonic()
        try:
            if spec.capture:
                completed = subprocess.run(
                    spec.argv,
                    cwd=spec.cwd,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=spec.timeout,
                )
                return RunResult(
                    returncode=completed.returncode,
                    elapsed=time.monotonic() - started,
                    stdout=completed.stdout,
                    stderr=completed.stderr,
                )
            completed = subprocess.run(
                spec.argv,
                cwd=spec.cwd,
                env=env,
                timeout=spec.timeout,
            )
            return RunResult(returncode=completed.returncode, elapsed=time.monotonic() - started)
        except FileNotFoundError as exc:
            return RunResult(
                returncode=127,
                elapsed=time.monotonic() - started,
                stderr=str(exc),
            )
        except subprocess.TimeoutExpired:
            return RunResult(
                returncode=124,
                elapsed=time.monotonic() - started,
                stderr=f"命令超时（{spec.timeout}s）",
            )
