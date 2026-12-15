"""可复用的前置检查项。"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

PASS = "pass"
WARN = "warn"
BLOCK = "block"

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
GENERATED_FILES = (
    "reference/cli.md",
    "reference/settings.md",
    "reference/environment.md",
    "reference/.preview-features.md",
)


@dataclass(frozen=True)
class Check:
    name: str
    status: str
    detail: str = ""
    hint: str = ""

    @property
    def blocking(self) -> bool:
        return self.status == BLOCK


def check_clean_tree(dirty: bool | None) -> Check:
    if dirty is None:
        return Check("工作区", BLOCK, "无法读取工作区状态", "请检查 git 仓库与权限后重试")
    if dirty:
        return Check("工作区", BLOCK, "存在未提交改动", "请先提交、清理或使用 Git 菜单处理")
    return Check("工作区", PASS, "干净")


def check_version(version: str) -> Check:
    if not SEMVER_RE.match(version):
        return Check("版本号", BLOCK, f"格式不合法：{version!r}", "版本应形如 0.13.15（无 v 前缀）")
    return Check("版本号", PASS, version)


def check_site_version(version: str, site_version: str | None) -> Check:
    if not site_version:
        return Check("站点版本", BLOCK, "无法读取 mkdocs.yml 中的版本号", "请确认版权行包含版本号")
    if site_version != version:
        return Check(
            "站点版本",
            BLOCK,
            f"待发布版本 {version} 与 mkdocs.yml 版本 {site_version} 不一致",
            "请先完成同步或更新 mkdocs.yml 版本号",
        )
    return Check("站点版本", PASS, site_version)


def check_tag_absent(tag: str, *, local_exists: bool, remote_exists: bool | None) -> Check:
    if local_exists:
        return Check("标签", BLOCK, f"本地已存在标签 {tag}", "请使用新的版本号，不要移动已有标签")
    if remote_exists is None:
        return Check(
            "标签",
            BLOCK,
            "无法确认远端标签状态",
            "请检查网络与 origin 访问权限后重试",
        )
    if remote_exists:
        return Check("标签", BLOCK, f"远端已存在标签 {tag}", "请使用新的版本号，不要移动已有标签")
    return Check("标签", PASS, f"{tag} 可用")


def check_generated_dir(directory: Path, required: Sequence[str] = GENERATED_FILES) -> Check:
    if not directory.exists():
        return Check("生成文件目录", BLOCK, f"目录不存在：{directory}", "请检查路径或改用 CI 同步")
    missing = [rel for rel in required if not (directory / rel).exists()]
    if missing:
        return Check(
            "生成文件目录",
            BLOCK,
            f"缺少 {len(missing)} 个文件：{', '.join(missing)}",
            "请确认指向包含 reference/ 的 docs 目录",
        )
    return Check("生成文件目录", PASS, str(directory))


def check_credentials(env: Mapping[str, str]) -> Check:
    present = [name for name in ("BING_NOW_API_KEY", "GOOGLE_SERVICE_ACCOUNT_JSON") if env.get(name)]
    if not present:
        return Check(
            "搜索凭据",
            BLOCK,
            "BING_NOW_API_KEY 与 GOOGLE_SERVICE_ACCOUNT_JSON 均未设置",
            "配置环境变量，或依赖 tag 发布后的部署工作流推送",
        )
    if len(present) == 1:
        return Check("搜索凭据", WARN, f"仅设置了 {present[0]}", "另一个服务会被跳过")
    return Check("搜索凭据", PASS, "Bing 与 Google 均已配置")


def check_gh(*, installed: bool, authenticated: bool) -> Check:
    if not installed:
        return Check("gh CLI", BLOCK, "未安装 gh", "安装 GitHub CLI 后执行 gh auth login")
    if not authenticated:
        return Check("gh CLI", BLOCK, "未登录 gh", "执行 gh auth login")
    return Check("gh CLI", PASS, "已安装并登录")


def blocking(checks: Sequence[Check]) -> list[Check]:
    return [item for item in checks if item.blocking]


def has_failures(checks: Sequence[Check]) -> bool:
    return any(item.blocking for item in checks)
