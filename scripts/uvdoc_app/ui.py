"""rich 渲染与 questionary 交互提示的封装。"""

from __future__ import annotations

from typing import Callable, Protocol, Sequence

from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .preflight import BLOCK, PASS, WARN, Check


class Cancelled(Exception):
    """用户取消当前操作（Ctrl+C 或 Esc）。"""


class Prompter(Protocol):
    def select(self, message: str, choices: Sequence[str], default: str | None = None) -> str: ...
    def checkbox(
        self, message: str, choices: Sequence[str], checked: Sequence[str] | None = None
    ) -> list[str]: ...
    def confirm(self, message: str, default: bool = False) -> bool: ...
    def text(
        self,
        message: str,
        default: str = "",
        validate: Callable[[str], bool | str] | None = None,
    ) -> str: ...
    def pause(self, message: str = "按回车返回菜单") -> None: ...


class QuestionaryPrompter:
    def _q(self):
        import questionary

        return questionary

    def select(self, message: str, choices: Sequence[str], default: str | None = None) -> str:
        answer = self._q().select(message, choices=list(choices), default=default).ask()
        if answer is None:
            raise Cancelled()
        return answer

    def checkbox(
        self, message: str, choices: Sequence[str], checked: Sequence[str] | None = None
    ) -> list[str]:
        answer = self._q().checkbox(
            message, choices=list(choices), checked=list(checked or [])
        ).ask()
        if answer is None:
            raise Cancelled()
        return list(answer)

    def confirm(self, message: str, default: bool = False) -> bool:
        answer = self._q().confirm(message, default=default).ask()
        if answer is None:
            raise Cancelled()
        return bool(answer)

    def text(
        self,
        message: str,
        default: str = "",
        validate: Callable[[str], bool | str] | None = None,
    ) -> str:
        answer = self._q().text(
            message, default=default, validate=validate or (lambda _: True)
        ).ask()
        if answer is None:
            raise Cancelled()
        return str(answer)

    def pause(self, message: str = "按回车返回菜单") -> None:
        answer = self._q().press_any_key_to_continue(message).ask()
        if answer is None:
            raise Cancelled()


class ConsoleUI:
    def __init__(self, prompter: Prompter | None = None, console: Console | None = None):
        self.console = console or Console()
        self.prompter = prompter or QuestionaryPrompter()

    # 渲染
    def print(self, *args, **kwargs) -> None:
        self.console.print(*args, **kwargs)

    def panel(self, title: str, body: str, style: str = "cyan") -> None:
        self.console.print(Panel(Text(body), title=title, border_style=style))

    def table(self, title: str, columns: Sequence[str], rows: Sequence[Sequence[object]]) -> None:
        table = Table(title=title, show_lines=False)
        for column in columns:
            table.add_column(str(column), overflow="fold")
        for row in rows:
            table.add_row(*[Text(str(cell)) for cell in row])
        if not rows:
            table.add_row(*[Text("（无）"), *[Text("") for _ in columns[1:]]])
        self.console.print(table)

    def success(self, message: str) -> None:
        self.console.print(Text(f"✔ {message}", style="green"))

    def info(self, message: str) -> None:
        self.console.print(Text(message, style="cyan"))

    def warn(self, message: str) -> None:
        self.console.print(Text(f"! {message}", style="yellow"))

    def error(self, message: str) -> None:
        self.console.print(Text(f"✘ {message}", style="red"))

    def rule(self, title: str = "") -> None:
        self.console.rule(escape(title) if title else "")

    def show_checks(self, checks: Sequence[Check]) -> None:
        for item in checks:
            style = {PASS: "green", WARN: "yellow", BLOCK: "red"}.get(item.status, "white")
            label = {PASS: "PASS", WARN: "WARN", BLOCK: "BLOCK"}.get(item.status, item.status)
            detail = f" — {item.detail}" if item.detail else ""
            hint = f"（{item.hint}）" if item.hint else ""
            self.console.print(Text(f"[{label}] {item.name}{detail}{hint}", style=style))

    # 交互
    def select(self, message: str, choices: Sequence[str], default: str | None = None) -> str:
        return self.prompter.select(message, choices, default)

    def checkbox(
        self, message: str, choices: Sequence[str], checked: Sequence[str] | None = None
    ) -> list[str]:
        return self.prompter.checkbox(message, choices, checked)

    def confirm(self, message: str, default: bool = False) -> bool:
        return self.prompter.confirm(message, default)

    def text(
        self,
        message: str,
        default: str = "",
        validate: Callable[[str], bool | str] | None = None,
    ) -> str:
        return self.prompter.text(message, default, validate)

    def pause(self, message: str = "按回车返回菜单") -> None:
        self.prompter.pause(message)
