# 自动化流程说明（维护者手册）

本手册面向 `uv-doc-zh` 仓库的维护者，说明上游同步、增量翻译、质量门禁、发布与搜索引擎推送的完整流程。
用户文档位于 `docs/`，本手册不参与 MkDocs 站点构建。

## 1. 总览

```mermaid
flowchart LR
    A[astral-sh/uv tag/commit] -->|docs/**/*.md| B[sync_upstream.py<br/>source/ 英文快照]
    A -->|cargo 生成 4 个 reference 页| B
    B -->|章节/块级 diff| C[translate.py<br/>Claude Code 增量翻译]
    C --> D[docs/ 中文译文]
    D -->|check_translation.py<br/>mkdocs build --strict| E{QA 通过?}
    E -->|否| C
    E -->|是| F[草稿 PR<br/>人工审阅合并]
    F -->|手动打 tag| G[ci.yml<br/>构建部署 GitHub Pages]
    G -->|git diff 选 URL| H[Bing / Google<br/>增量推送]
```

**自动化与人工的边界**

| 环节 | 自动化 | 人工 |
|---|---|---|
| 拉取上游版本、生成 reference 页 | `sync-upstream.yml` | 可手动 dispatch / 本地执行 |
| 更新 `source/`、报告、版本号 | `sync_upstream.py` | 审阅同步 PR |
| 增量翻译 | `translate.py` 调用 Claude Code | 确认批次、审阅译文、修复结构异常 |
| 质量门禁与构建 | `check_translation.py`、`pr-check.yml` | 处理 error / allowlist |
| 合并 | — | 人工合并 PR（不自动合并） |
| 发布 | `ci.yml`（tag 触发） | 人工打 tag |
| 搜索推送 | `push_changed_urls.py`（部署后） | 必要时手动全量补推 |

## 2. 环境准备

### 本地环境

- Python 3.13（见 `.python-version`）与 [uv](https://docs.astral.sh/uv/)。
- 安装依赖与常用命令：

```bash
uv sync --frozen --group dev
uv run pytest -q
UV_ANALYTICS_PROVIDER= UV_GOOGLE_ANALYTICS_KEY= UV_CLARITY_PROJECT_ID= \
  uv run mkdocs build --strict
```

- 翻译需要本机可执行的 `claude` CLI（Claude Code），默认复用现有登录；`translate.py` 通过 `claude -p --json-schema` 调用，模型默认 `sonnet`，可用 `--model` 或 `TRANSLATE_MODEL` 覆盖。
- 只有**本地生成 reference 页**时才需要 Rust/cargo；CI 由 `generate-reference` job 完成（见第 3 节）。
- 依赖源在 `pyproject.toml` 中配置为腾讯云镜像；如遇镜像 502，可检查或切换为公网地址 `https://mirrors.cloud.tencent.com/pypi/simple/`。

### 本地生成 reference 页（可选）

`reference/cli.md`、`reference/settings.md`、`reference/environment.md`、`reference/.preview-features.md` 不在上游 git 仓库中，而是由上游构建时生成。本地同步时如果没有这些文件，`sync_upstream.py` 会保留旧文件并给出 `generated_pending` 警告。

需要本地生成时：

```bash
# 1) 准备上游源码（tag 形如 0.13.15，无 v 前缀）
git clone --depth 1 --branch 0.13.15 https://github.com/astral-sh/uv.git /tmp/uv-src
cd /tmp/uv-src

# 2) 运行四个生成器（上游 rust-toolchain.toml 可能固定版本；可用已安装版本覆盖）
cargo --locked dev generate-options-reference
cargo --locked dev generate-cli-reference
cargo --locked dev generate-env-vars-reference
cargo --locked dev generate-preview-features-reference

# 3) 回到本仓库执行同步（--generated-dir 指向包含 reference/ 的 docs 目录）
uv run scripts/sync_upstream.py --ref 0.13.15 --generated-dir /tmp/uv-src/docs
```

### GitHub Secrets

| Secret | 用途 |
|---|---|
| `ANALYTICS_PROVIDER` | 构建时注入 `UV_ANALYTICS_PROVIDER` |
| `GOOGLE_ANALYTICS_KEY` | 构建时注入 `UV_GOOGLE_ANALYTICS_KEY` |
| `CLARITY_PROJECT_ID` | 构建时注入 `UV_CLARITY_PROJECT_ID` |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | Google Indexing API 服务账号 JSON |
| `BING_NOW_API_KEY` | Bing IndexNow key（同时用于 `keyLocation`） |
| `ANTHROPIC_API_KEY` | 可选；仅当同步工作流 `translate=true` 时使用 |

`GITHUB_TOKEN` 由 Actions 自动提供，用于 `resolve` job 查询最新 release 与创建 PR。

## 3. 每周自动同步流程

工作流：`.github/workflows/sync-upstream.yml`

- **定时触发**：每周一 02:00 UTC，从默认分支（`main`）读取工作流运行。
- **手动触发**：`workflow_dispatch`，输入：

| 输入 | 默认 | 说明 |
|---|---|---|
| `ref` | 空（最新 release） | 上游 tag/commit，如 `0.13.15` |
| `translate` | `false` | 是否在 CI 中运行翻译（需要 `ANTHROPIC_API_KEY`） |
| `dry_run` | `false` | 只生成报告与校验，不创建 PR |

示例：

```bash
# 只同步并开草稿 PR（默认）
gh workflow run sync-upstream.yml --ref main -f ref=0.13.15 -f translate=false -f dry_run=false

# 只读验证最新 release，不开 PR
gh workflow run sync-upstream.yml --ref main -f dry_run=true

# 在 CI 中同步并自动翻译（需配置 ANTHROPIC_API_KEY）
gh workflow run sync-upstream.yml --ref main -f ref=0.13.15 -f translate=true
```

执行顺序：

1. **resolve**：解析 `ref`；留空时取 `astral-sh/uv` 最新 release tag。
2. **generate-reference**：checkout 上游指定 ref，安装 Rust 与 cargo 缓存，执行四个 `cargo --locked dev generate-*-reference`，把生成文件作为 artifact `generated-reference` 上传（含隐藏文件 `.preview-features.md`）。
3. **sync**：
   - checkout（`fetch-depth: 0`、`fetch-tags: true`）、`uv sync --frozen`；
   - 下载 artifact 到 `.upstream/generated`；
   - `uv run scripts/sync_upstream.py --ref <ref> --generated-dir .upstream/generated`：
     - 下载上游 tarball 的 `docs/**/*.md`，写入 `source/`（排除 `reference/contributing.md`）；
     - 合并生成页，展开 `concepts/preview.md` 的 preview snippet；
     - 生成 `.upstream/sync-report.json`，更新 `.upstream/state.json` 与 `mkdocs.yml` 版本号；
   - 可选翻译（`translate=true`）：`uv run scripts/translate.py --execute`；
   - `check_translation.py --changed-from origin/main` 与 `mkdocs build --strict`；
   - 上传报告 artifact；`dry_run` 时跳过 PR；
   - 否则由 `peter-evans/create-pull-request` 创建**草稿 PR**：分支 `auto/upstream-<run_id>`，**base 为 `main`**，只包含入库的 `source/`、`docs/`、`mkdocs.yml`、`.upstream/state.json`、`.translate/state.json`（不含未入库的 `.translate/memory.json`）。`add-paths` 只能列仓库中已存在的路径，列出不存在的路径会让整次 `git add` 失败。

自动同步 PR 不会自动合并，也不会自动打 tag。合并同步 PR 后，再按第 5 节翻译或直接进入发布（如本批次无内容变更）。

## 4. 交互式 CLI（uvdoc）

入口：`uv run scripts/uvdoc.py`。CLI 通过子进程调用前述维护脚本，不改变脚本和工作流的行为；所有写操作与远程操作都会先展示计划再确认。

**启动前置条件**

- 交互菜单需要终端（TTY）；无参数在非交互终端下只打印帮助并退出。
- 远程操作（PR、Actions、tag）需要本机 `gh` 已安装并完成 `gh auth login`。
- 翻译需要本机 `claude` CLI 可用；真实搜索推送至少需要一个搜索服务凭据。
- `uv sync --frozen` 确保 `rich` / `questionary` 等依赖已安装。

**主菜单**

| 菜单 | 作用 |
|---|---|
| 状态与报告 | 仪表盘（版本、上游/译文基线、分支、工作区）、刷新/查看待翻译页面、同步报告、allowlist |
| 同步上游文档 | 本地同步（dry-run 预览 → 确认写入）或 CI 同步（dispatch `sync-upstream.yml` 并定位新运行） |
| 翻译待处理内容 | 预览待翻译页面；按全部/顶层目录/自定义 `--files`/多选目标页选择范围；确认后执行；失败后重新计算剩余 |
| 质量门禁与构建 | 变更页或全量 QA、`mkdocs build --strict`、`pytest` |
| Git 与 PR | 基于 `origin/main` 创建分支、按路径暂存并提交、push、创建草稿 PR、查看检查、确认合并 |
| 发布版本（tag） | 发布检查清单（工作区、版本、标签、目标提交、QA、构建、测试），输入完整标签名确认后打 tag/push |
| 搜索引擎推送 | 人工补推/重试；先 dry-run 再确认真实推送 |
| GitHub Actions | 最近运行列表、等待运行、查看失败日志、触发 `sync-upstream.yml` |
| 帮助 | 指向本手册与底层脚本 `--help` |

**安全约束**

- 同步前要求工作区干净；翻译、发布、合并、打 tag 前展示计划并要求确认。
- `--allow-drift`、`--prune`、`--seed` 等高级参数不放入主流程，仍使用原脚本。
- PR 创建默认草稿、base 为 `main`；合并要求检查全部通过并单独确认。
- 发布检查绑定当前 HEAD 与 `origin/main`，要求 `mkdocs.yml` 版本号与 tag 一致，tag 指向已验证的远端提交；推送 tag 后不自动执行搜索推送（由部署工作流完成）。
- 搜索推送是人工入口：先以相同参数 dry-run，再确认真实推送；`--all` 需要二次确认；两个凭据都缺失时阻止执行。
- 临时 JSON 报告在仓库外生成并清理，不污染工作区。

**非交互子命令**

```bash
uv run scripts/uvdoc.py status [--json]
uv run scripts/uvdoc.py sync [--ref REF] [--generated-dir DIR | --skip-generated] [--dry-run] [--check] [--prune] [--no-version]
uv run scripts/uvdoc.py translate [--files ...] [--targets ...] [--dry-run|--execute] [--mock] [--model ...]
uv run scripts/uvdoc.py check [--changed-from REF] [--build] [--strict-links] [--json PATH]
uv run scripts/uvdoc.py build
uv run scripts/uvdoc.py test
uv run scripts/uvdoc.py pr [--list | --create ... | --checks PR | --merge PR]
uv run scripts/uvdoc.py release VERSION [--check-only]
uv run scripts/uvdoc.py search-push [--since REF | --all] [--dry-run] [--max-google N]
uv run scripts/uvdoc.py workflow list|run|watch|logs
```

子命令只执行单个明确动作，不再隐式串联后续步骤；退出码沿用底层脚本（0/1/2）。

## 5. 日常翻译流程

同步 PR 合并（或检出待翻译分支）后，在本地执行：

```bash
# 1) 查看待翻译页面/章节与规模（不调用模型、不写文件）
uv run scripts/translate.py --dry-run

# 2) 按需分批执行翻译
uv run scripts/translate.py --execute --files getting-started guides
uv run scripts/translate.py --execute --files concepts
uv run scripts/translate.py --execute --files reference/cli.md \
  --targets reference/cli/add.md reference/cli/run.md

# 3) 质量门禁与构建
uv run scripts/check_translation.py --changed-from origin/main
UV_ANALYTICS_PROVIDER= UV_GOOGLE_ANALYTICS_KEY= UV_CLARITY_PROJECT_ID= \
  uv run mkdocs build --strict

# 4) 提交并开 PR
git add -A && git commit -m "docs(translate): ..."
git push -u origin <branch>
gh pr create --draft --base main --head <branch>
```

**过滤参数**

- `--files`：按 source 相对路径过滤；可为文件或目录前缀，例如 `getting-started`、`guides`、`concepts`、`pip`、`reference/cli.md`、`reference/settings.md`、`reference/environment.md`。
- `--targets`：按 docs 相对路径过滤（支持 `fnmatch` 通配），用于从 `reference/cli.md` 中只处理部分命令页。
- 两个参数可组合使用。

**增量机制**

- 用 `.translate/state.json` 记录每个译文页对应的源章节、层级与哈希；`translate.py` 以 `.upstream/state.json` 的 `local_base_commit`（或 `--base-ref`）作为旧 source 基准做 diff。
- 普通章节按块（段落、代码块、列表、admonition、tab 等）比较；只把变化的块发给模型。
- CLI 参考页的 `<dl class="cli-reference">` 按 `<dt id>` **条目级**比较：只翻译变化的 `<dd>`，`<dt>`、`id`、`href`、选项名从源文原样复制。
- 未变化章节字节级保留；检测到目标页人工修改（`target_raw_hash` 不一致）时标记 `manual_drift` 并默认跳过，`--allow-drift` 才覆盖。
- 新章节自动补充英文锚点（`{#source-key}`）；settings 新章节按 `H3→H2`、`H4→H3` 降级，CLI 主命令 `H2→H1`。
- 失败的单页不会中断其他页，但脚本最终返回非零；dry-run 可输出 JSON 报告（`--json`）。

**首次建立基线**（仅初始化或重建时使用）：

```bash
uv run scripts/translate.py --seed
```

`--seed` 会根据当前 `source/` 与 `docs/` 重建 `.translate/state.json`，不要在上游已更新但译文未更新的情况下执行，否则会把未翻译内容误标为已同步。

**调试**：`--mock` 使用伪翻译（不调用模型），用于测试流程与结构。

## 6. 命令速查

### `scripts/sync_upstream.py`

| 参数 | 说明 |
|---|---|
| `--ref <tag/commit/latest>` | 上游版本，默认 `latest`（最新 release） |
| `--repo <owner/repo>` | 覆盖 `sync-map.yml` 中的上游仓库 |
| `--generated-dir <dir>` | cargo 生成文件所在目录（包含 `reference/...`） |
| `--skip-generated` | 不读取生成文件，保留现有生成页（与 `--generated-dir` 互斥） |
| `--dry-run` | 只输出差异报告，不写文件 |
| `--check` | 基线校验；存在意外差异时非零退出 |
| `--allow-generated-pending` | `--check` 时忽略尚未更新的生成页 |
| `--prune` | 删除上游已移除的 `source/` 文件 |
| `--no-version` | 不更新 `mkdocs.yml` 版本号 |
| `--state` / `--report` / `--source-dir` / `--config` | 覆盖默认路径 |

```bash
uv run scripts/sync_upstream.py --ref 0.13.15 --dry-run
uv run scripts/sync_upstream.py --ref 0.11.23 --check --allow-generated-pending
uv run scripts/sync_upstream.py --ref 0.13.15 --generated-dir /tmp/uv-src/docs
```

### `scripts/translate.py`

| 参数 | 说明 |
|---|---|
| `--dry-run` | 默认模式；只显示任务与预估字符数 |
| `--execute` | 调用 Claude Code 执行翻译并写回 |
| `--seed` | 重建 `.translate/state.json` 基线 |
| `--files ...` | 限定 source 相对路径（文件或目录前缀） |
| `--targets ...` | 限定 docs 相对路径（精确或 glob） |
| `--base-ref <ref>` | 旧 source 的 git ref；默认 `local_base_commit` 或 `HEAD` |
| `--allow-drift` | 覆盖检测到人工修改的目标章节 |
| `--mock` | 使用伪翻译（测试用） |
| `--model <name>` | 覆盖默认模型（默认 `TRANSLATE_MODEL` 或 `sonnet`） |
| `--max-budget-usd <amount>` | 传给 Claude CLI 的预算上限（若支持） |
| `--json <path>` | dry-run 报告输出路径 |

### `scripts/check_translation.py`

| 参数 | 说明 |
|---|---|
| `--changed-from <git-ref>` | 只检查该 ref 以来变化的译文页 |
| `--build` | 额外执行 `mkdocs build --strict`（自动清空 analytics 环境变量） |
| `--strict-links` | 链接集合不一致视为 error（默认仅 warning） |
| `--allowlist <file>` | 指定白名单，默认 `translation-allowlist.yml` |
| `--state <file>` | 读取 `.translate/state.json` 辅助章节对齐 |
| `--json <path>` | 输出 JSON 报告 |

```bash
uv run scripts/check_translation.py                     # 全量
uv run scripts/check_translation.py --changed-from origin/main
uv run scripts/check_translation.py --build --json .translate/check.json
```

### `scripts/push_changed_urls.py`

| 参数 | 说明 |
|---|---|
| `--since <ref>` | 上一发布 tag/commit；默认自动寻找上一 semver tag |
| `--all` | 推送 sitemap 中全部 URL |
| `--dry-run` | 只打印待推送 URL |
| `--max-google <n>` | Google Indexing API 每日配额上限（默认 200） |
| `--strict` | 任何失败都非零退出 |
| `--sitemap` / `--docs-dir` / `--mkdocs` | 覆盖默认路径 |

运行前需要先构建站点（生成 `site/sitemap.xml`），并设置 `BING_NOW_API_KEY`、`GOOGLE_SERVICE_ACCOUNT_JSON`。仓库根目录的 `push_urls_to_search_engines.py` 是旧的**全量**推送脚本，仅作手动备用，CI 已改用 `scripts/push_changed_urls.py`。

## 7. 配置与状态文件

| 文件 | 作用 | 说明 |
|---|---|---|
| `sync-map.yml` | source→docs 映射规则 | `providers`（github/generated）、`source_only`、`exclude`、`manual`、`splits`（cli/settings/environment）、`snippets`、`front_matter`、`link_rewrites` |
| `glossary.yml` | 术语表 | 每项 `en`/`zh`，可选 `aliases`、`do_not_translate`；翻译时只注入命中的术语 |
| `translation-allowlist.yml` | QA 白名单 | 字段 `rule`/`path`/`match`/`reason`/`expires`；条目上限 50；过期条目不生效 |
| `.upstream/state.json` | 上游同步状态 | `ref`、`commit`、`local_base_commit`、`providers`、`files`（sha256 与章节哈希）、`excluded`、`source_only` |
| `.translate/state.json` | 翻译状态 | `source_ref`、`pages`（每个目标页的源章节 `key`、`target_key`、`target_level`、`source_semantic_hash`、`target_raw_hash`、`blocks`、`new` 标记） |
| `prompts/translate_system.md` | 翻译系统提示词 | 规则、术语与输出约定 |
| `schemas/translate.schema.json` | Claude 结构化输出 schema | 不要加 `$schema` 字段，Claude CLI 校验器不接受 2020-12 URI |
| `.claude/agents/uv-doc-translator.md` | 交互式翻译 agent | 供人工单页翻译使用，不参与自动流程 |
| `tests/` | pytest 用例 | 解析、映射、URL、块级翻译、CLI 条目翻译、报告 |

不列入版本控制的产物：`.upstream/generated/`、`.upstream/sync-report.json`、`.translate/check-*.json`、`.translate/memory.json`、`site/`、根目录 `sitemap.xml`。

**`sync-map.yml` 关键约定**

- `source_only`：保留在 `source/` 但不翻译（`reference/internals/index.md`、`reference/policies/index.md`、`reference/troubleshooting/index.md`、`reference/.preview-features.md`）。
- `exclude`：不写入 `source/`（`reference/contributing.md`，上游为 snippet include 且不在 nav）。
- `manual`：同步 source 但不自动翻译（`reference/benchmarks.md` 为人工重写）。
- `splits.cli`：`source/reference/cli.md` 的 `## uv ...` 章节映射到 `docs/reference/cli/<slug>.md`（`## uv` → `index.md`）。
- `splits.settings`：`## Project metadata` → `project-metadata.md`，`## Configuration` → `configuration.md`，内部设置项降一级标题。
- `snippets`：`concepts/preview.md` 的 `--8<-- "docs/reference/.preview-features.md"` 在同步时展开。
- `link_rewrites`：拆分页之间的链接自动改写；`contributing` 指向上游 CONTRIBUTING。

**`.translate/memory.json`**：由 `translate.py --execute` 写出，但当前**尚未用于复用**（只记录源块，不读取缓存），可视为占位文件；不入库，由 `.gitignore` 忽略，也不列入同步 PR 的 `add-paths`。

## 8. 翻译规则与结构约定

- 只翻译自然语言；代码、命令、URL、路径、版本号、选项名、环境变量名保持原样；代码块中的自然语言注释允许翻译，但注释符号保留。
- 链接 `[文本](链接)` 只翻译文本；显式英文锚点 `{#english-anchor}` 必须保留；admonition（`!!!`、`???`）、tab（`=== "..."`）、表格与 HTML 属性保持。
- CLI 参考 HTML：`<h3 class="cli-reference">` 标题统一为 `用法`/`参数`/`选项`/`命令`；`<dt>`、`id`、`href`、`<code>` 选项名从源文复制；只翻译 `<dd>` 文本。
- 普通页：标题层级与源文一致；新章节追加 `{#source-key}` 锚点。
- settings 拆分页：源 `###` → 目标 `##`，`####` → `###`；子项 `build-backend_*` 的锚点由源标题保留。
- environment 页：变量标题保持 `### \`VAR\``，分组标题 `##`。
- `reference/cli/index.md` 页内锚点会在翻译时改写为拆分页链接（`#uv-auth` → `./auth.md`）。

**结构异常的处理原则**（新增/删除章节、标题无锚点导致对齐失败时）：

1. 先看 `translate.py --dry-run` 与 `check_translation.py` 的报错（`section-missing`、`code-block-*`、`cli-*`）。
2. 不要直接相信状态中的 `target_key`；对照 0.11.23 旧源（`git show <local_base_commit>:source/...`）与新源，确认章节是新增、删除还是移动。
3. 优先按**代码签名**（代码块/Usage 行的非注释内容）匹配旧译文正文，按源顺序在新页中重建；无法匹配的带代码章节再重译。
4. 代码块与围栏一律以源文为准（模型输出偶有丢行/重复）；新 section 可用 `new_heading` 规则生成标题。
5. 重建后刷新 `.translate/state.json` 的 `target_key` 与哈希，确保下一次 dry-run 为 0。
6. 对拆分的 CLI 页，使用条目级 `translate_cli_dl` 补齐缺失选项，避免整表重译。

## 9. 质量门禁与 allowlist

`check_translation.py` 检查（规则名即 JSON 报告中的 `rule`）：

- `section-missing`、`section` 相关：源章节在目标页缺失。
- `code-block-count`、`code-content`、`code-fence`：代码块数量/非注释行/语言围栏不一致（shell 语言之间允许互换）。
- `cli-heading-count`、`cli-label`、`cli-entry-count`、`cli-entry-id`、`cli-entry-name`、`cli-entry-href`：CLI HTML 结构、标题、条目与锚点。
- `link-missing`（默认 warning；`--strict-links` 为 error）、`link-target`：源链接缺失或相对目标不存在。
- `untranslated`：正文段落无 CJK 且英文词数超阈值。
- `front-matter-*`：YAML 合法性、必需字段、中文 description 长度。
- `mkdocs-build`：`--build` 时的严格构建结果。

Allowlist 条目示例：

```yaml
entries:
  - rule: cli-entry-count
    path: docs/reference/cli/export.md
    match: "CLI 条目数量不一致"
    reason: "译文基于较新版本，待同步后校准"
    expires: "2027-06-30"
```

- 每条必须有理由和过期时间；条目总数超过 50 会直接报错。
- 过期条目会被忽略（不再豁免）。
- 发布前建议清理已不再触发的条目。

## 10. 发布与回滚

### 发布前检查清单

```bash
uv run scripts/translate.py --dry-run          # 应为 0 待处理
uv run scripts/check_translation.py            # 应为 0 error
uv run pytest -q
UV_ANALYTICS_PROVIDER= UV_GOOGLE_ANALYTICS_KEY= UV_CLARITY_PROJECT_ID= \
  uv run mkdocs build --strict
```

同时确认：

- `mkdocs.yml` 的 copyright 版本号与即将发布的 tag 一致（同步时已自动更新）；
- `translation-allowlist.yml` 没有过期或不再需要的条目；
- 待发布的提交已合并到 `main`。

### 打 tag 与部署

tag 命名与上游一致，**不带 `v` 前缀**（如 `0.13.15`）：

```bash
git fetch origin main
git tag -a 0.13.15 -m "uv 中文文档 0.13.15" origin/main
git push origin 0.13.15
```

推送 tag 后触发 `.github/workflows/ci.yml`（`Build Documentation`）：

1. `uv sync --frozen`；
2. `uv run mkdocs gh-deploy --force` 部署到 GitHub Pages；
3. `push_changed_urls.py`：
   - 用 `git describe` 找上一个 `*.*.*` tag；存在则 `--since <prev>`，只推送变化的 URL；
   - 首次发布没有上一 tag，使用 `--all` 全量推送；
   - Bing IndexNow 按 500/批；Google Indexing API 默认上限 200/天，带重试。

查看运行与日志：

```bash
gh run list --workflow ci.yml --limit 5
gh run watch <run-id> --exit-status
```

### 回滚

- 站点内容回滚：通过 revert 提交后打一个新的 tag 重新部署（tag 不应移动/删除）。
- 搜索引擎已推送的 URL 无法撤回；`push_changed_urls.py` 目前不发送 `URL_DELETED`。
- 若部署失败，先看 Actions 日志；修复后重新打一个 patch tag 发布。

## 11. 故障排查

| 现象 | 排查与处理 |
|---|---|
| 本地 `uv sync` 报镜像 502 | 检查 `pyproject.toml` 的 index；腾讯云内网地址在非腾讯云环境不可用，可改用 `https://mirrors.cloud.tencent.com/pypi/simple/` |
| Rust 工具链下载失败 / 版本不匹配 | 上游 `rust-toolchain.toml` 可能固定版本；`Cargo.toml` 的 `rust-version` 是最低要求，可用本机已安装版本 `cargo +1.99.1 --locked dev ...` 覆盖 |
| 本地同步没有生成页 | 生成文件目录缺失或不完整、或使用 `--skip-generated` 时会有 `generated_pending` 警告并保留旧生成页；按第 2 节在本地生成或让 CI 生成 |
| Claude CLI 报 `--json-schema is not a valid JSON Schema` | 检查 `schemas/translate.schema.json` 是否包含 `$schema`（需移除）；确认使用本项目 schema |
| 翻译超时 / 认证失败 | 确认本机 `claude` 已登录；CI 需 `ANTHROPIC_API_KEY`；`--model` 可切换模型 |
| `translate.py --dry-run` 显示大量页面 | 确认 `--base-ref` / `.upstream/state.json` 的 `local_base_commit` 指向同步前的提交；首次追赶按批次使用 `--files` 或 `--targets` |
| QA 报 `section-missing` / 代码块错位 | 按第 8 节结构异常流程修复；不要用 `--allow-drift` 盲目覆盖，先核对源结构 |
| QA 报 `cli-entry-count` | 用条目级逻辑补齐/移除选项；必要时直接调用 `translate_cli_dl`，不要整表重译 |
| 自动同步没有在周一运行 | 定时工作流从**默认分支**（`main`）运行；确认 `main` 上有 `.github/workflows/sync-upstream.yml` 且仓库 Actions 未禁用 |
| 自动同步 PR 目标分支不是 `main` | PR base 固定为 `main`；检查 `sync-upstream.yml` 的 `base` 配置 |
| `Create draft PR` 报 `fatal: pathspec '...' did not match any files` | `add-paths` 里有仓库中不存在的路径，整次 `git add` 失败；删除该路径或改为已入库的路径/目录 |
| `Create draft PR` 报 `GitHub Actions is not permitted to create or approve pull requests` | 打开仓库 Settings → Actions → General → Workflow permissions 的 "Allow GitHub Actions to create and approve pull requests"，或执行 `gh api -X PUT repos/<owner>/<repo>/actions/permissions/workflow -f default_workflow_permissions=read -f can_approve_pull_request_reviews=true` |
| 发布时没有找到上一 tag | 首次发布会回退 `--all` 全量推送；之后确保 tag 形如 `0.13.15` |
| Google 推送部分失败 / 跳过 | 默认每日配额 200；检查 `--max-google` 与日志中的失败 URL；`--strict` 可将失败变为非零退出 |
| Bing 推送失败 | 检查 `BING_NOW_API_KEY` 及 `https://uv.oaix.tech/<key>.txt` 是否存在 |

## 12. 已知限制与注意事项

- `.translate/memory.json` 仅写出、不入库、未用于复用（`.gitignore` 已忽略，避免弄脏工作区影响发布前的工作区检查），翻译成本主要依靠块级/条目级 diff 控制。
- CI 翻译（`translate=true`）目前不传 `--bare`，依赖 `ANTHROPIC_API_KEY` 环境变量；本地翻译默认使用 Claude Code 登录。
- `reference/benchmarks.md` 是人工重写页（`manual`），不会自动翻译。
- `reference/contributing.md` 被排除，相关链接重写到上游 CONTRIBUTING。
- 定时工作流从默认分支 `main` 运行，PR base 也是 `main`；工作流文件有改动时合并到 `main` 后才会被定时任务采用。
- 仓库根目录的 `push_urls_to_search_engines.py` 仅作手动全量备用，CI 使用 `scripts/push_changed_urls.py`。
- 自动流程不会自动合并 PR 或自动打 tag，这两个动作保留为人工确认。

## 13. 文件索引

| 路径 | 说明 |
|---|---|
| `scripts/sync_upstream.py` | 上游同步与差异报告 |
| `scripts/translate.py` | 增量翻译编排（seed / dry-run / execute） |
| `scripts/check_translation.py` | 质量门禁 |
| `scripts/push_changed_urls.py` | 增量推送搜索引擎 |
| `scripts/lib/sections.py` | Markdown 章节/块解析与哈希 |
| `scripts/lib/mapping.py` | source→docs 映射、拆分页、链接重写、章节对齐 |
| `scripts/lib/providers.py` | GitHub tarball 与生成文件读取、snippet 展开 |
| `scripts/lib/report.py` | 同步报告 |
| `scripts/lib/llm.py` | Claude CLI 封装与 JSON schema 处理 |
| `scripts/lib/urls.py` | docs 路径 → 站点 URL |
| `scripts/lib/search_engines.py` | Bing IndexNow / Google Indexing API 推送 |
| `scripts/lib/state.py` | 状态文件读写（原子写入） |
| `sync-map.yml` | 映射、排除项、front matter、链接重写配置 |
| `glossary.yml` | 术语表 |
| `translation-allowlist.yml` | QA 白名单 |
| `prompts/translate_system.md` | 翻译系统提示词 |
| `schemas/translate.schema.json` | 翻译输出 schema |
| `.upstream/state.json` | 上游同步状态（入库） |
| `.translate/state.json` | 翻译状态（入库） |
| `.github/workflows/sync-upstream.yml` | 每周同步/手动同步工作流 |
| `.github/workflows/pr-check.yml` | PR 测试、QA 与构建检查 |
| `.github/workflows/ci.yml` | tag 发布部署与搜索推送 |
| `tests/` | 单元测试 |
