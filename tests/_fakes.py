"""uvdoc 测试用的 FakeRunner / FakePrompter。"""

from __future__ import annotations

from collections import deque
from io import StringIO
from pathlib import Path
from typing import Callable

from rich.console import Console

from uvdoc_app.context import RepoContext
from uvdoc_app.process import RunResult, RunSpec
from uvdoc_app.ui import Cancelled, ConsoleUI


def make_ctx(tmp_path: Path) -> RepoContext:
    return RepoContext(
        root=tmp_path,
        scripts_dir=tmp_path / "scripts",
        python="/usr/bin/python3",
        launch_dir=tmp_path,
    )


def make_ui(prompter) -> ConsoleUI:
    return ConsoleUI(
        prompter=prompter,
        console=Console(file=StringIO(), width=120, force_terminal=False),
    )


class FakeRunner:
    def __init__(self, handler: Callable[[RunSpec], RunResult] | None = None):
        self.handler = handler
        self.specs: list[RunSpec] = []

    def run(self, spec: RunSpec) -> RunResult:
        self.specs.append(spec)
        if self.handler is not None:
            return self.handler(spec)
        return RunResult(0)

    @property
    def argvs(self) -> list[list[str]]:
        return [spec.argv for spec in self.specs]

    def matching(self, needle: str) -> list[list[str]]:
        return [argv for argv in self.argvs if any(needle in part for part in argv)]


class FakePrompter:
    def __init__(
        self,
        *,
        selects: list[str] | tuple[str, ...] = (),
        confirms: list[bool] | tuple[bool, ...] = (),
        texts: list[str] | tuple[str, ...] = (),
        checkboxes: list[list[str]] | tuple[list[str], ...] = (),
    ):
        self.selects = deque(selects)
        self.confirms = deque(confirms)
        self.texts = deque(texts)
        self.checkboxes = deque(checkboxes)

    def select(self, message: str, choices, default=None) -> str:
        if not self.selects:
            raise Cancelled()
        return self.selects.popleft()

    def checkbox(self, message: str, choices, checked=None) -> list[str]:
        if not self.checkboxes:
            raise Cancelled()
        return self.checkboxes.popleft()

    def confirm(self, message: str, default: bool = False) -> bool:
        if not self.confirms:
            raise Cancelled()
        return self.confirms.popleft()

    def text(self, message: str, default: str = "", validate=None) -> str:
        if not self.texts:
            raise Cancelled()
        value = self.texts.popleft()
        if validate is not None and validate(value) is not True:
            raise AssertionError(f"text validation failed for {value!r}")
        return value

    def pause(self, message: str = "按回车返回菜单") -> None:
        return None
