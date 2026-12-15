"""本次交互会话的缓存对象（不落盘）。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TranslationPreview:
    returncode: int
    stats: dict = field(default_factory=dict)
    pages: list[dict] = field(default_factory=list)
    stdout: str = ""
    stderr: str = ""
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and self.returncode == 0


@dataclass
class CheckReport:
    returncode: int
    errors: int = 0
    warnings: int = 0
    checked_pages: int = 0
    issues: list[dict] = field(default_factory=list)
    warning_items: list[dict] = field(default_factory=list)
    stdout: str = ""
    stderr: str = ""
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and self.errors == 0


@dataclass
class GateResult:
    head: str
    name: str
    ok: bool
    detail: str = ""


@dataclass
class Session:
    preview: TranslationPreview | None = None
    gates: dict[str, GateResult] = field(default_factory=dict)

    def invalidate_preview(self) -> None:
        self.preview = None

    def invalidate_gates(self) -> None:
        self.gates.clear()

    def _key(self, head: str, name: str, scope: str) -> str:
        return f"{head}:{scope}:{name}"

    def record_gate(
        self,
        head: str,
        name: str,
        ok: bool,
        detail: str = "",
        *,
        scope: str = "full",
        clean: bool = True,
    ) -> None:
        # 脏工作区上的结果无法代表提交内容，不进入可复用缓存。
        if not clean:
            return
        self.gates[self._key(head, name, scope)] = GateResult(head, name, ok, detail)

    def gate(self, head: str, name: str, *, scope: str = "full") -> GateResult | None:
        return self.gates.get(self._key(head, name, scope))
