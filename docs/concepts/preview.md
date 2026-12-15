---
subtitle: Preview features
description: uv 预览功能（preview features）详解：介绍如何通过 --preview 标志、UV_PREVIEW 环境变量或 uv.toml 配置文件启用/禁用 uv 的选择性预览功能，涵盖 json-output、pylock、format、malware-check 等全部可用预览特性的说明与使用指南。
---

# 预览功能

uv 包含选择性启用的预览功能，旨在收集社区反馈，并在向所有用户开放之前，确保这些变更确实能带来净收益。

## 启用预览功能

要启用所有预览功能，请使用 `--preview` 标志：

```console
$ uv run --preview ...
```

或者，设置 `UV_PREVIEW` 环境变量：

```console
$ UV_PREVIEW=1 uv run ...
```

要启用特定的预览功能，请使用 `--preview-features` 标志：

```console
$ uv run --preview-features foo ...
```

`--preview-features` 标志可以重复使用以启用多个功能：

```console
$ uv run --preview-features foo --preview-features bar ...
```

或者，功能可以以逗号分隔列表的形式提供：

```console
$ uv run --preview-features foo,bar ...
```

`UV_PREVIEW_FEATURES` 环境变量也可以类似地使用，例如：

```console
$ UV_PREVIEW_FEATURES=foo,bar uv run ...
```

预览功能也可以在 `uv.toml` 中启用，或者在 `pyproject.toml` 和 PEP 723 元数据中的 `[tool.uv]` 下启用：

```toml
preview-features = ["foo", "bar"]
```

设置 `preview-features = true` 可以启用所有预览功能。

部分预览功能在配置文件加载之前就已生效，因此无法通过配置文件启用。

为了向后兼容性，启用不存在的预览功能会发出警告，但不会报错，无论来自何种配置来源。

## 使用预览功能

通常，如果行为变更是由用户交互触发的，则无需更改任何预览设置即可使用预览功能。例如，当 `pylock.toml` 支持处于预览阶段时，你可以直接使用 `uv pip install` 配合 `pylock.toml` 文件，而无需额外配置，因为指定 `pylock.toml` 文件本身就表明你希望使用该功能。不过，系统会显示一条警告，提示该功能处于预览阶段。启用该预览功能可以消除此警告。

## 锁文件中的预览功能 {#preview-features-in-the-lockfile}
如果预览功能改变了 `uv.lock` 的结构，则只有在该功能处于启用状态时，才能从该锁文件进行安装。要降级锁文件，请禁用该功能并运行 `uv sync --refresh`。如果 uv 在没有该功能的情况下无法读取锁定的包，就无法保留这些包的版本或哈希值。在这种情况下，请使用 `uv sync --refresh --upgrade` 从头解析所有包。

## 可用的预览功能

以下预览功能目前可用：

- `add-bounds`：允许配置 [`uv add` 的默认边界](../reference/settings/configuration.md#add-bounds)。
- `json-output`：允许在各种 uv 命令中使用 `--output-format json`。
- `package-conflicts`：允许在包级别定义工作区冲突。
- `pylock`：允许从 `pylock.toml` 文件安装。
- `python-install-default`：允许[安装 `python` 和 `python3` 可执行文件](./python-versions.md#installing-python-executables)。
- `format`：允许使用 `uv format`。
- `index-exclude-newer`：允许在已配置的包索引上设置 `exclude-newer`。
- `azure-endpoint`：允许使用 Azure 凭据对 Azure Blob Storage 端点的请求进行签名。
- `native-auth`：允许将凭据存储在[系统原生位置](../concepts/authentication/http.md#the-uv-credentials-store)。
- `auth-helper`：允许将 `uv auth helper` 用作外部工具的凭据辅助工具。
- `workspace-metadata`：允许使用 `uv workspace metadata`。
- `workspace-dir`：允许使用 `uv workspace dir`。
- `workspace-list`：允许使用 `uv workspace list`。
- `target-workspace-discovery`：使用包含本地 `uv run` 目标的目录（而非当前工作目录）作为项目和工作区发现的起点。此功能在配置加载之前就已生效。
- `project-directory-must-exist`：拒绝无效的 `--project` 路径，而不是发出警告并继续执行。除 `uv init` 外，该路径必须已作为目录存在或指向一个 `pyproject.toml` 文件。此功能在配置加载之前就已生效。
- `malware-check`：允许 `uv sync` 及其他命令在安装包之前通过 [OSV](https://osv.dev) 检查恶意软件。

### `add-bounds` {#add-bounds}
[`add-bounds`](../reference/settings/configuration.md#add-bounds) 设置用于控制 `uv add` 添加的默认版本界限。依赖项可以不使用默认的下界，而是约束到主版本或次版本范围，或固定到精确版本。

### `adjust-ulimit` {#adjust-ulimit}
在 Unix 上，uv 会在启动时提高进程的打开文件软限制，最高可提升至硬限制。这有助于避免并发操作期间出现 "too many open files" 错误，并且子进程会继承提高后的限制。

### ### `artifact-hash-filtering` {#artifact-hash-filtering}
`uv pip compile --generate-hashes` 命令会将生成的哈希限制为所选二进制策略与构建策略允许的产物。例如，当禁用源代码构建时，源代码分发版的哈希将被省略。

### ### `audit-command` {#audit-command}
`uv audit` 和 `uv tool audit` 命令会检查项目以及已安装工具的依赖项是否存在已知漏洞。工具审计使用由
[`tool-install-locks`](#tool-install-locks) 功能记录的锁文件；同时启用这两个功能即可消除
`uv tool audit` 的预览警告。

### `auth-helper` {#auth-helper}
[`uv auth helper`](./authentication/cli.md#using-credentials-with-external-tools) 命令允许外部工具通过 uv 获取 HTTP 凭据。它目前支持 Bazel 凭据助手协议：从标准输入读取 JSON 请求，并在凭据可用时写出包含认证头的 JSON 响应。

### `azure-endpoint` {#azure-endpoint}
uv 可以使用 Azure 凭据对发往 Azure Blob Storage 端点的请求进行身份验证。设置
[`UV_AZURE_ENDPOINT_URL`](../reference/environment.md#uv_azure_endpoint_url) 以指定端点；
身份验证使用默认的 Azure 凭据链，包括 Azure CLI 凭据与工作负载标识。

### `batch-export` {#batch-export}
`uv export --batch` 选项从包含 `[[export]]` 条目的 TOML 清单中导出多个依赖项选择。每个条目指定一个 `output-file` 以及各自的包、extra 和依赖组选择；输出路径相对于该清单。

### `build-dependency-check` {#build-dependency-check}
在非隔离的 `uv build` 之前，uv 会检查所选环境是否满足已声明的、由后端报告的以及传递性的构建要求。该检查会在构建前报告缺失或不兼容的构建依赖项；可使用 `--skip-dependency-check` 跳过该检查。

### `build-dependency-hashes` {#build-dependency-hashes}
`--require-build-hashes` 选项要求为每个构建依赖项提供哈希，包括传递依赖项。当构建依赖项在构建、项目解析和安装期间被下载时，该选项适用。有关配置和例外情况，请参阅[项目构建依赖项哈希](./projects/build.md#project-build-dependency-hashes)。

### `build-lazy-imports` {#build-lazy-imports}
在 CPython 3.15 及更高版本上调用构建后端时，uv 会启用惰性导入。这可以减少构建期间导入所执行的工作，但也可能改变第三方构建后端在导入时的副作用。

### `cache-physical-space` {#cache-physical-space}
缓存清理会报告回收的物理磁盘空间，在 macOS 和 Linux 上会考虑硬链接与写时复制克隆。如果无法测量某个条目的已分配大小，uv 会报告一个下界；其他平台则继续使用较粗略的估算。详情请参阅[清理缓存](./cache.md#clearing-the-cache)。

### `cache-size` {#cache-size}
`uv cache size` 命令用于报告 uv 缓存的总大小。它支持人类可读的输出和机器可读的字节数；启用此功能后将不再显示预览警告。

### `centralized-project-envs` {#centralized-project-envs}
uv 会将默认的[项目虚拟环境](./projects/layout.md#centralized-project-environments)存储在其缓存中，并尝试将 `.venv` 链接到该缓存环境。切换解释器时会选中单独的缓存环境，这些环境之后可以复用。显式指定的环境路径以及通过 `--active` 选择的环境不会被集中管理。

### `check-command` {#check-command}
`uv check` 命令使用 ty 进行 Python 类型检查。它使用项目环境来解析导入，并可在检查前同步该环境；启用此功能后将不再显示预览警告。

### `content-addressed-cache` {#content-addressed-cache}
uv 通过内容的摘要来标识缓存的 wheel 归档。内容相同的归档可以共享同一个缓存条目，从而在多次遇到相同 wheel 内容时减少重复。

### `detect-module-conflicts` {#detect-module-conflicts}
当多个包将相互冲突的 Python 模块安装到同一环境时，uv 会发出警告。此类冲突可能导致导入结果取决于安装顺序，即使这些包的分发包名称各不相同。

### `extra-build-dependencies` {#extra-build-dependencies}
[`extra-build-dependencies`](./projects/config.md#augmenting-build-dependencies) 设置可以在不禁用构建隔离的情况下，扩充包声明的构建依赖项。它可以补充缺失的构建依赖项，或者在 `match-runtime = true` 时，确保某个构建依赖项使用与项目环境相同的版本。

### `format-command` {#format-command}
`uv format` 命令使用 Ruff 格式化 Python 代码，并在需要时下载格式化器。它还可以通过 `--check` 检查格式，或通过 `--diff` 显示建议的更改；启用此功能后，预览警告将不再显示。

### `frozen-lockfile` {#frozen-lockfile}
冻结项目命令可以在没有工作空间的 `pyproject.toml` 文件的情况下使用 `uv.lock`。自动发现要求锁文件的修订版本为 5 或更高，该修订版本记录了无需清单文件即可选择依赖项所需的工作空间信息。

### `gcs-endpoint` {#gcs-endpoint}
uv 可以使用 Google Cloud 凭据对发往 Google Cloud Storage 端点的请求进行身份验证。设置 [`UV_GCS_ENDPOINT_URL`](../reference/environment.md#uv_gcs_endpoint_url) 以指定端点；身份验证使用 `GOOGLE_APPLICATION_CREDENTIALS` 或应用默认凭据（Application Default Credentials）。

### `http2-keep-alive` {#http2-keep-alive}
对于存在活动请求的 HTTP/2 连接，uv 在 15 秒内没有收到传入数据后会发送一个 `PING`。如果对端错过了确认截止时间，uv 会关闭该连接，并中断所有共享该连接的请求。部分服务器会限制客户端发送 ping 的频率。

确认超时为读取超时的三分之一，最小 10 秒，最大 20 秒。默认的 30 秒 [`UV_HTTP_TIMEOUT`](../reference/environment.md#uv_http_timeout) 会给对端留出 10 秒的响应时间。上传使用各自的[上传超时](../reference/environment.md#uv_upload_http_timeout)。即使对端确认了 ping，请求在等待数据时仍可能超时。

### ### `index-by-name` {#index-by-name}
`--index` 和 `--default-index` 选项除了接受 URL，还接受已配置的包索引的名称。例如，`--index internal` 会选择名为 `internal` 的已配置索引，因此无需在命令行中重复其 URL。

### `index-exclude-newer` {#index-exclude-newer}
每个已配置的包索引都可以设置自己的 [`exclude-newer`](./indexes.md#configuring-exclude-newer-for-an-index) 截止时间，覆盖该索引所提供包的全局截止时间。将值设置为 `false` 可禁用某个索引的截止时间；针对特定包的 `exclude-newer-package` 值仍然优先。

### ### `index-hash-algorithm` {#index-hash-algorithm}
每个已配置的包索引都可以通过 `hash-algorithm` 设置[要求使用哈希算法](./indexes.md#requiring-a-hash-algorithm)。uv 会在锁文件中记录该算法的哈希值；如果某个发行版未声明该哈希，uv 会直接报错，而不是选择其他可用的算法。

### `init-project-flag` {#init-project-flag}
`uv init` 命令会拒绝已弃用的 `--project` 选项。要选择在何处创建项目，请将目标目录作为位置参数传入，例如 `uv init my-project`。

### `json-output` {#json-output}
支持 `--output-format json` 的命令（例如 `uv tree`）可以生成供其他工具使用的机器可读输出。这些 JSON schema 是实验性的，可能会在不预先通知的情况下发生变化；启用此功能即可消除预览警告。

### `lock-without-metadata` {#lock-without-metadata}
uv 会从 `uv.lock` 中省略 `package.metadata` 表，但远程 URL 和 Git 依赖项除外。这些依赖项的元数据会保留，以便 uv 无需网络访问即可检查这些来源是否仍被请求或已过期。

### `lockfile-format-check` {#lockfile-format-check}
使用 `--locked` 或 `--check` 的命令会拒绝不符合规范格式的锁文件，即使该锁文件能够被解析。这样，除了检查解析是否为最新之外，格式检查也成为锁文件检查的一部分。

### `lockfile-normalization` {#lockfile-normalization}
uv 在写入锁文件时会合并等价的依赖声明。这减少了记录的需求、约束、覆盖、排除和依赖组中的重复声明。

### `malware-check` {#malware-check}
`uv sync` 命令及其他安装命令可在安装前使用 [OSV](https://osv.dev) 检查包是否含有恶意软件。此检查针对已知的恶意包，而 [`uv audit`](#audit-command) 则检查依赖项是否存在已知漏洞。

### `metadata-json` {#metadata-json}
uv 构建后端在构建出的 wheel 中，除标准的 `METADATA` 和 `WHEEL` 文件外，还会包含 `METADATA.json` 和 `WHEEL.json` 文件。这些附加文件以 JSON 格式提供包与 wheel 的元数据。

### `minimum-libc-version` {#minimum-libc-version}
[`minimum-libc-version`](./resolution.md#minimum-libc-version) 设置指定通用解析期间必须支持的最旧 glibc 或 musl 版本。将其与 `required-environments` 配合使用，可以为选定的 Linux 环境要求兼容的 wheel，同时不排除较新 libc 版本的 wheel。

### `missing-exclude-newer-package-lock` {#missing-exclude-newer-package-lock}
当解析出的依赖项中不存在对应的包时，uv 会从锁文件中省略 `exclude-newer-package` 条目。这样可避免无关包的截止时间被写入 `uv.lock`。

### `native-auth` {#native-auth}
`uv auth` 命令会将凭据存储到[系统原生位置](./authentication/http.md#the-uv-credentials-store)，在 macOS 上使用 Keychain Services，在 Windows 上使用 Credential Manager，在 Linux 上使用 Secret Service API。uv 只会检索它自己存储的凭据，而不会检索由其他应用程序保存的凭据。

### `package-conflicts` {#package-conflicts}
除了 extras 或依赖组之间的冲突之外，工作空间成员还可以在包级别声明[冲突依赖项](./resolution.md#conflicting-dependencies)。这样一来，要求不兼容的成员可以共享同一个锁文件，前提是它们不会被同时安装。

### `packaged-init` {#packaged-init}
`uv init` 命令默认会创建一个打包应用，包含 `src/` 布局、构建系统和脚本入口点。这让新应用无需 `--package` 即可获得可安装的包结构。

### `project-directory-must-exist` {#project-directory-must-exist}
`--project` 选项会拒绝无效路径，而不是发出警告并继续在当前目录中运行。除 `uv init` 外，路径必须已作为目录存在，或指向一个 `pyproject.toml` 文件。此特性在配置加载之前生效，因此必须通过命令行或环境变量启用。

### `proxy-index` {#proxy-index}
允许使用[代理索引](./indexes.md#proxy-indexes)。

### ### `publish-require-normalized` {#publish-require-normalized}
`uv publish` 命令要求分发文件名必须规范化。在选择要上传的分发包时，名称未规范化的文件会被跳过。

### `pylock` {#pylock}
`uv pip install` 和 `uv pip sync` 命令可以从 `pylock.toml` 文件安装依赖项，该文件是标准化的 Python 锁文件格式。例如，使用 `uv pip install -r pylock.toml` 或 `uv pip sync pylock.toml`；启用此功能将消除预览警告。

### `pypi-attestations` {#pypi-attestations}
为 `uv publish` 添加发布证明（attestation）支持。生成证明需要使用可信发布（trusted publishing）。

### `python-install-default` {#python-install-default}
`uv python install --default` 选项会在带版本号的可执行文件旁安装 `python` 和 `python3`
可执行文件，从而无需指定次版本号即可使用由 uv 管理的 Python。当未请求任何版本且未找到
`.python-version` 文件时，启用此特性还会使 `uv python install` 默认创建这些可执行文件。
有关安装位置以及如何处理现有可执行文件的详细信息，请参阅
[安装 Python 可执行文件](./python-versions.md#installing-python-executables)。

### `reject-dynamic-version-exact` {#reject-dynamic-version-exact}
对于动态版本未写入锁文件的本地包，uv 会拒绝作用域限定为该包精确版本的覆盖与排除。即使作用域与当前构建不匹配，该版本也可能在两次构建之间发生变化。从作用域中省略 `version`，或声明静态包版本。

### `relocatable-envs-default` {#relocatable-envs-default}
uv 默认创建可重定位的虚拟环境，其入口点和激活脚本使用相对路径。这样，移动环境时不会使这些脚本失效，但任意二进制文件和非标准脚本并不保证可重定位。使用 `uv venv --no-relocatable` 可选择退出。

### `resolution-inputs` {#resolution-inputs}
uv 会从锁文件中省略冗余的运行时约束，以及未使用的覆盖、排除项、依赖项元数据和针对特定包的上传截止时间。它会记录解析期间参考了哪些设置（包括回溯过程中参考的设置），因此即使相关包未出现在最终依赖图中，影响过解析的设置也能保留下来。

### `s3-endpoint` {#s3-endpoint}
uv 可以使用 AWS Signature Version 4 对发往兼容 S3 的存储端点的请求进行身份验证。设置 [`UV_S3_ENDPOINT_URL`](../reference/environment.md#uv_s3_endpoint_url) 以指定端点；凭证从已配置的 AWS 凭证来源获取。

### `sbom-export` {#sbom-export}
`uv export --format cyclonedx1.5` 命令以 CycloneDX 1.5 JSON 格式导出软件物料清单。它以可供软件清单与安全工具使用的格式描述已锁定的依赖项。

### ### `special-conda-env-names` {#special-conda-env-names}
名为 `base` 或 `root` 的 Conda 环境与其他命名环境一样，会依据其路径进行分类。仅凭名称本身并不会让 uv 将用户创建的环境视为 Conda 的基础安装。

### `target-workspace-discovery` {#target-workspace-discovery}
对于本地 `uv run` 目标，uv 会从包含该目标的目录开始进行项目和工作空间发现，而不是从当前工作目录开始。此特性在配置加载之前生效，因此必须通过命令行或环境变量启用。

### `toml-backwards-compatibility` {#toml-backwards-compatibility}
构建源代码分发版时，uv 构建后端会以 TOML 1.0 格式重写 `pyproject.toml`，以兼容较旧的构建工具。原始文件会以 `pyproject.toml.orig` 的形式包含在源代码分发版中。

### `tool-install-locks` {#tool-install-locks}
uv 会为每个已安装的工具存储一个 `uv.lock` 文件，并在后续的安装与升级中复用它。锁文件记录了该工具解析后的依赖项，同时提供 `uv tool audit` 所使用的依赖信息。

### `venv-redirect-files` {#venv-redirect-files}
uv 支持 `.venv` 重定向文件（[PEP 832](https://peps.python.org/pep-0832/)）。启用此功能后，预览警告将不再出现。

### `venv-safe-clear` {#venv-safe-clear}
`uv venv --clear` 选项会拒绝清空不包含 `pyvenv.cfg` 文件的目录。这有助于在目标目录并非虚拟环境时避免删除无关文件；使用 `--force` 可显式允许清空此类目录。

### `wheel-variants` {#wheel-variants}
启用对 [wheel 变体](https://peps.python.org/pep-0825/) 的实验性支持。

### ### `workspace-dir` {#workspace-dir}
`uv workspace dir` 命令会打印工作空间根目录的路径。使用 `--package` 可以打印某个工作空间成员的路径，例如 `--package my-package`。

### `workspace-list` {#workspace-list}
`uv workspace list` 命令会列出工作空间成员的名称，每行一个名称。使用 `--paths` 可以改为显示它们的路径，例如在将工作空间目录传递给其他工具时。

### ### `workspace-list-scripts` {#workspace-list-scripts}
`uv workspace list --scripts` 命令会列出工作空间根目录下带有内联元数据的独立 Python 脚本。它会输出相对于工作空间根目录的脚本路径，使工具能够独立于工作空间成员来发现脚本。

### `workspace-metadata` {#workspace-metadata}
`uv workspace metadata` 命令会公开工作空间及其已解析依赖项的结构化信息，供其他工具使用。其输出为实验性功能，可能会发生变化；使用 `--sync` 可包含从可导入模块到提供这些模块的包的映射。

## 禁用预览功能

`--no-preview` 选项可用于禁用预览功能。
