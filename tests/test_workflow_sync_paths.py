"""工作流回归测试：create-pull-request 的 add-paths 只能列仓库中已存在的路径。"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/sync-upstream.yml"


def _create_pr_step(workflow: dict) -> dict:
    for job in workflow["jobs"].values():
        for step in job.get("steps", []):
            uses = step.get("uses", "")
            if uses.startswith("peter-evans/create-pull-request@"):
                return step
    raise AssertionError("未找到 peter-evans/create-pull-request 步骤")


def test_create_pr_add_paths_all_exist():
    workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    step = _create_pr_step(workflow)
    paths = [
        line.strip()
        for line in step["with"]["add-paths"].splitlines()
        if line.strip()
    ]
    assert paths, "add-paths 不应为空"
    # action 对 add-paths 只执行一次 git add，任一不存在的路径都会让整次暂存失败。
    missing = [path for path in paths if not (ROOT / path).exists()]
    assert missing == [], f"add-paths 中存在仓库里不存在的路径: {missing}"
