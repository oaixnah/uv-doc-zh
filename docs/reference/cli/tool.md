---
title: uv tool
description: uv tool 命令行参考文档，详细介绍了 uv 工具管理子命令的用法，包括 uv tool run（运行 Python 包命令）、uv tool install（安装工具）、uv tool upgrade（升级工具）、uv tool list（列出已安装工具）、uv tool uninstall（卸载工具）、uv tool update-shell（更新 PATH 配置）和 uv tool dir（显示工具目录路径），涵盖所有选项参数、环境变量配置、PyTorch 后端选择、平台目标指定等高级功能。
---

# uv tool
运行并安装由 Python 包提供的命令

<h3 class="cli-reference">用法</h3>

```
uv tool [OPTIONS] <COMMAND>
```

<h3 class="cli-reference">命令</h3>

<dl class="cli-reference"><dt><a href="#uv-tool-run"><code>uv tool run</code></a></dt><dd><p>运行由 Python 包提供的命令</p></dd>
<dt><a href="#uv-tool-install"><code>uv tool install</code></a></dt><dd><p>安装由 Python 包提供的命令</p></dd>
<dt><a href="#uv-tool-upgrade"><code>uv tool upgrade</code></a></dt><dd><p>升级已安装的工具</p></dd>
<dt><a href="#uv-tool-list"><code>uv tool list</code></a></dt><dd><p>列出已安装的工具</p></dd>
<dt><a href="#uv-tool-audit"><code>uv tool audit</code></a></dt><dd><p>审计已安装的工具及其依赖项</p></dd>
<dt><a href="#uv-tool-uninstall"><code>uv tool uninstall</code></a></dt><dd><p>卸载工具</p></dd>
<dt><a href="#uv-tool-update-shell"><code>uv tool update-shell</code></a></dt><dd><p>确保工具可执行文件目录位于 <code>PATH</code> 中</p></dd>
<dt><a href="#uv-tool-dir"><code>uv tool dir</code></a></dt><dd><p>显示 uv 工具目录的路径</p></dd>
</dl>

### uv tool run
运行由 Python 包提供的命令。

默认情况下，假定要安装的包与命令名一致。

命令名可以包含精确版本，格式为 `<package>@<version>`，例如 `uv tool run ruff@0.3.0`。如果需要更复杂的版本指定，或命令由其他包提供，请使用 `--from`。

`uvx` 可用于调用 Python，例如 `uvx python` 或 `uvx python@<version>`。Python 解释器将在独立的虚拟环境中启动。

如果该工具之前已安装（即通过 `uv tool install`），除非请求了特定版本或使用了 `--isolated` 标志，否则将使用已安装的版本。

`uvx` 是 `uv tool run` 的便捷别名，两者行为完全相同。

如果未提供命令，则显示已安装的工具。

包会被安装到 uv 缓存目录中的临时虚拟环境中。

<h3 class="cli-reference">用法</h3>

```
uv tool run [OPTIONS] [COMMAND]
```

<h3 class="cli-reference">选项</h3>

<dl class="cli-reference">
<dt id="uv-tool-run--allow-insecure-host"><a href="#uv-tool-run--allow-insecure-host"><code>--allow-insecure-host</code></a>, <code>--trusted-host</code> <i>allow-insecure-host</i></dt><dd><p>允许与主机建立不安全的连接。</p>
<p>可多次提供。</p>
<p>应接收主机名（例如 <code>localhost</code>）、主机-端口对（例如 <code>localhost:8080</code>）或 URL（例如 <code>https://localhost</code>）。</p>
<p>警告：此列表中的主机不会根据系统的证书存储进行验证。仅在来源已经过验证的安全网络中使用 <code>--allow-insecure-host</code>，因为它绕过 SSL 验证，可能使你暴露于中间人攻击。</p>
<p>也可通过 <code>UV_INSECURE_HOST</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--build-constraints"><a href="#uv-tool-run--build-constraints"><code>--build-constraints</code></a>, <code>--build-constraint</code>, <code>-b</code> <i>build-constraints</i></dt><dd><p>在构建源代码分发版时，使用给定的 requirements 文件约束构建依赖项 [env: <code>UV_BUILD_CONSTRAINT</code>=]</p>
<p>约束文件是类似 <code>requirements.txt</code> 的文件，仅控制所安装依赖项的<em>版本</em>。但是，将某个包包含在约束文件中<em>不会</em>触发该包的安装。</p>
</dd>
<dt id="uv-tool-run--cache-dir"><a href="#uv-tool-run--cache-dir"><code>--cache-dir</code></a> <i>cache-dir</i></dt><dd><p>缓存目录的路径。</p>
<p>在 macOS 和 Linux 上默认为 <code>$XDG_CACHE_HOME/uv</code> 或 <code>$HOME/.cache/uv</code>，在 Windows 上默认为 <code>%LOCALAPPDATA%\uv\cache</code>。</p>
<p>要查看缓存目录的位置，请运行 <code>uv cache dir</code>。</p>
<p>也可通过 <code>UV_CACHE_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--color"><a href="#uv-tool-run--color"><code>--color</code></a> <i>color-choice</i></dt><dd><p>控制输出中颜色的使用。</p>
<p>默认情况下，uv 在写入终端时会自动检测是否支持颜色。</p>
<p>可选值：</p>
<ul>
<li><code>auto</code>:  仅在输出发往支持颜色的终端或 TTY 时启用彩色输出</li>
<li><code>always</code>:  无论检测到的环境如何，都启用彩色输出</li>
<li><code>never</code>:  禁用彩色输出</li>
</ul></dd>
<dt id="uv-tool-run--compile-bytecode"><a href="#uv-tool-run--compile-bytecode"><code>--compile-bytecode</code></a>, <code>--compile</code></dt><dd><p>安装后将 Python 文件编译为字节码。</p>
<p>默认情况下，uv 不会将 Python（<code>.py</code>）文件编译为字节码（<code>__pycache__/*.pyc</code>）；而是在首次导入模块时才延迟执行编译。对于启动时间至关重要的用例，例如 CLI 应用和 Docker 容器，可以启用此选项，以更长的安装时间换取更快的启动速度。</p>
<p>启用后，安装操作（例如 <code>uv pip install</code>）将编译已安装或重新安装的 Python 文件。执行同步操作的命令（例如 <code>uv sync</code> 或 <code>uv run</code>）将处理整个 site-packages 目录，包括未被修改的包。</p>
<p>也可通过 <code>UV_COMPILE_BYTECODE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--config-file"><a href="#uv-tool-run--config-file"><code>--config-file</code></a> <i>config-file</i></dt><dd><p>用于配置的 <code>uv.toml</code> 文件路径。</p>
<p>虽然 uv 配置可以包含在 <code>pyproject.toml</code> 文件中，但在此上下文中不允许这样做。</p>
<p>也可通过 <code>UV_CONFIG_FILE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--config-setting"><a href="#uv-tool-run--config-setting"><code>--config-setting</code></a>, <code>--config-settings</code>, <code>-C</code> <i>config-setting</i></dt><dd><p>要传递给 PEP 517 构建后端的设置，以 <code>KEY=VALUE</code> 对的形式指定</p>
</dd>
<dt id="uv-tool-run--config-settings-package"><a href="#uv-tool-run--config-settings-package"><code>--config-settings-package</code></a>, <code>--config-settings-package</code> <i>config-settings-package</i></dt><dd><p>要为特定包传递给 PEP 517 构建后端的设置，以 <code>PACKAGE:KEY=VALUE</code> 对的形式指定</p>
</dd>
<dt id="uv-tool-run--constraints"><a href="#uv-tool-run--constraints"><code>--constraints</code></a>, <code>--constraint</code>, <code>-c</code> <i>constraints</i></dt><dd><p>使用给定的 requirements 文件约束版本 [env: <code>UV_CONSTRAINT</code>=]</p>
<p>约束文件是类似 <code>requirements.txt</code> 的文件，仅控制所安装依赖项的<em>版本</em>。但是，将某个包包含在约束文件中<em>不会</em>触发该包的安装。</p>
<p>这等价于 pip 的 <code>--constraint</code> 选项。</p>
</dd>
<dt id="uv-tool-run--default-index"><a href="#uv-tool-run--default-index"><code>--default-index</code></a> <i>default-index</i></dt><dd><p>默认包索引（默认：<a href="https://pypi.org/simple">https://pypi.org/simple</a>）。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或采用相同格式布局的本地目录。</p>
<p>通过此标志给出的索引优先级低于通过 <code>--index</code> 标志指定的所有其他索引。</p>
<p>在 <code>uv.toml</code> 或 <code>pyproject.toml</code> 中配置的索引可以按名称选择。启用 <code>index-by-name</code> 预览功能，可优先使用索引名称而不是相对路径。</p>
<p>也可通过 <code>UV_DEFAULT_INDEX</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--directory"><a href="#uv-tool-run--directory"><code>--directory</code></a> <i>directory</i></dt><dd><p>在运行命令之前切换到给定目录。</p>
<p>相对路径以给定目录为基准解析。</p>
<p>如果只想更改项目根目录，请参见 <code>--project</code>。</p>
<p>也可通过 <code>UV_WORKING_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--env-file"><a href="#uv-tool-run--env-file"><code>--env-file</code></a> <i>env-file</i></dt><dd><p>从 <code>.env</code> 文件加载环境变量。</p>
<p>可多次提供，后续文件会覆盖先前文件中定义的值。</p>
<p>也可通过 <code>UV_ENV_FILE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--exclude-newer"><a href="#uv-tool-run--exclude-newer"><code>--exclude-newer</code></a> <i>exclude-newer</i></dt><dd><p>将候选包限制为在给定日期之前上传的那些包。</p>
<p>该日期比较的是每个单独分发产物的上传时间（即每个文件上传到包索引的时间），而不是包版本的发布日期。</p>
<p>接受 RFC 3339 时间戳（例如 <code>2006-12-02T02:07:43Z</code>）、采用相同格式的本地日期（例如 <code>2006-12-02</code>，根据系统配置的时区解析）、“友好”格式的时长（例如 <code>24 hours</code>、<code>1 week</code>、<code>30 days</code>）或 ISO 8601 时长（例如 <code>PT24H</code>、<code>P7D</code>、<code>P30D</code>）。</p>
<p>时长不考虑本地时区的语义，并始终假定一天为 24 小时，将其解析为固定的秒数（例如忽略夏令时转换）。不允许使用月和年等日历单位。</p>
<p>使用 <code>false</code> 可禁用 <code>exclude-newer</code>。</p>
<p>也可通过 <code>UV_EXCLUDE_NEWER</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--exclude-newer-package"><a href="#uv-tool-run--exclude-newer-package"><code>--exclude-newer-package</code></a> <i>exclude-newer-package</i></dt><dd><p>将特定包的候选包限制为在给定日期之前上传的那些包。</p>
<p>接受 <code>PACKAGE=DATE</code> 格式的包-日期对，其中 <code>DATE</code> 是 RFC 3339 时间戳（例如 <code>2006-12-02T02:07:43Z</code>）、采用相同格式的本地日期（例如 <code>2006-12-02</code>，根据系统配置的时区解析）、“友好”格式的时长（例如 <code>24 hours</code>、<code>1 week</code>、<code>30 days</code>）或 ISO 8601 时长（例如 <code>PT24H</code>、<code>P7D</code>、<code>P30D</code>）。</p>
<p>时长不考虑本地时区的语义，并始终假定一天为 24 小时，将其解析为固定的秒数（例如忽略夏令时转换）。不允许使用月和年等日历单位。</p>
<p>可为不同的包多次提供。</p>
</dd>
<dt id="uv-tool-run--extra-index-url"><a href="#uv-tool-run--extra-index-url"><code>--extra-index-url</code></a> <i>extra-index-url</i></dt><dd><p>（已弃用：请改用 <code>--index</code>）除 <code>--index-url</code> 之外还要使用的额外包索引 URL。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或采用相同格式布局的本地目录。</p>
<p>通过此标志提供的所有索引优先于 <code>--index-url</code> 指定的索引（后者默认为 PyPI）。提供多个 <code>--extra-index-url</code> 标志时，较早的值优先。</p>
<p>也可通过 <code>UV_EXTRA_INDEX_URL</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--find-links"><a href="#uv-tool-run--find-links"><code>--find-links</code></a>, <code>-f</code> <i>find-links</i></dt><dd><p>除在注册表索引中找到的候选分发包外，还要搜索的位置。</p>
<p>如果是路径，目标必须是一个目录，且其顶层包含以 wheel 文件（<code>.whl</code>）或源代码分发版（例如 <code>.tar.gz</code> 或 <code>.zip</code>）形式存在的包。</p>
<p>如果是 URL，该页面必须包含一个平铺的链接列表，其中的链接指向符合上述格式的包文件。</p>
<p>也可通过 <code>UV_FIND_LINKS</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--fork-strategy"><a href="#uv-tool-run--fork-strategy"><code>--fork-strategy</code></a> <i>fork-strategy</i></dt><dd><p>跨 Python 版本和平台为给定包选择多个版本时使用的策略。</p>
<p>默认情况下，uv 会针对每个受支持的 Python 版本（<code>requires-python</code>）优化选择每个包的最新版本，同时尽量减少跨平台选择的版本数量。</p>
<p>在 <code>fewest</code> 下，uv 会尽量减少每个包所选版本的数量，优先选择与更大范围受支持的 Python 版本或平台兼容的较旧版本。</p>
<p>也可通过 <code>UV_FORK_STRATEGY</code> 环境变量设置。</p><p>可选值：</p>
<ul>
<li><code>fewest</code>:  优化选择每个包最少数量的版本。如果较旧版本与更大范围受支持的 Python 版本或平台兼容，则可能优先选择它们</li>
<li><code>requires-python</code>:  针对每个受支持的 Python 版本，优化选择每个包受支持的最新版本</li>
</ul></dd>
<dt id="uv-tool-run--from"><a href="#uv-tool-run--from"><code>--from</code></a> <i>from</i></dt><dd><p>使用给定包提供该命令。</p>
<p>默认情况下，假定包名与命令名匹配。</p>
</dd>
<dt id="uv-tool-run--help"><a href="#uv-tool-run--help"><code>--help</code></a>, <code>-h</code></dt><dd><p>显示此命令的简明帮助</p>
</dd>
<dt id="uv-tool-run--index"><a href="#uv-tool-run--index"><code>--index</code></a> <i>index</i></dt><dd><p>解析依赖项时，除默认索引外还要使用的索引。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或采用相同格式布局的本地目录。</p>
<p>通过此标志提供的所有索引优先于 <code>--default-index</code> 指定的索引（后者默认为 PyPI）。提供多个 <code>--index</code> 标志时，较早的值优先。</p>
<p>在 <code>uv.toml</code> 或 <code>pyproject.toml</code> 中配置的索引可以按名称选择。启用 <code>index-by-name</code> 预览功能，可优先使用索引名称而不是相对路径。</p>
<p>可通过 Unix 上的 <code>./</code> 或 <code>../</code>，以及 Windows 上的 <code>.\\</code>、<code>..\\</code>、<code>./</code> 或 <code>../</code>，将相对路径与索引名称区分开。</p>
<p>也可通过 <code>UV_INDEX</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--index-strategy"><a href="#uv-tool-run--index-strategy"><code>--index-strategy</code></a> <i>index-strategy</i></dt><dd><p>针对多个索引 URL 进行解析时使用的策略。</p>
<p>默认情况下，uv 会在给定包可用的第一个索引处停止，并将解析限制在该第一个索引中存在的包（<code>first-index</code>）。这可防止“依赖混淆”攻击，攻击者可能借此将同名恶意包上传到备用索引。</p>
<p>也可通过 <code>UV_INDEX_STRATEGY</code> 环境变量设置。</p><p>可选值：</p>
<ul>
<li><code>first-index</code>:  仅使用为给定包名返回匹配结果的第一个索引中的结果</li>
<li><code>unsafe-first-match</code>:  在所有索引中搜索每个包名，先穷尽第一个索引中的版本，再继续搜索下一个索引</li>
<li><code>unsafe-best-match</code>:  在所有索引中搜索每个包名，优先选择找到的“最佳”版本。如果某个包版本存在于多个索引中，则只查看第一个索引中的条目</li>
</ul></dd>
<dt id="uv-tool-run--index-url"><a href="#uv-tool-run--index-url"><code>--index-url</code></a>, <code>-i</code> <i>index-url</i></dt><dd><p>（已弃用：请改用 <code>--default-index</code>）Python 包索引的 URL（默认：<a href="https://pypi.org/simple">https://pypi.org/simple</a>）。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或采用相同格式布局的本地目录。</p>
<p>通过此标志指定的索引优先级低于通过 <code>--extra-index-url</code> 标志指定的所有其他索引。</p>
<p>也可通过 <code>UV_INDEX_URL</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--isolated"><a href="#uv-tool-run--isolated"><code>--isolated</code></a></dt><dd><p>在隔离的虚拟环境中运行该工具，忽略任何已安装的工具 [env: UV_ISOLATED=]</p>
</dd>
<dt id="uv-tool-run--keyring-provider"><a href="#uv-tool-run--keyring-provider"><code>--keyring-provider</code></a> <i>keyring-provider</i></dt><dd><p>尝试使用 <code>keyring</code> 对索引 URL 进行身份验证。</p>
<p>目前仅支持 <code>--keyring-provider subprocess</code>，它会配置 uv 使用 <code>keyring</code> CLI 来处理身份验证。</p>
<p>默认为 <code>disabled</code>。</p>
<p>也可通过 <code>UV_KEYRING_PROVIDER</code> 环境变量设置。</p><p>可选值：</p>
<ul>
<li><code>disabled</code>:  不使用 keyring 进行凭据查找</li>
<li><code>subprocess</code>:  使用 <code>keyring</code> 命令进行凭据查找</li>
</ul></dd>
<dt id="uv-tool-run--lfs"><a href="#uv-tool-run--lfs"><code>--lfs</code></a></dt><dd><p>从 Git 添加依赖项时是否使用 Git LFS</p>
</dd>
<dt id="uv-tool-run--link-mode"><a href="#uv-tool-run--link-mode"><code>--link-mode</code></a> <i>link-mode</i></dt><dd><p>从全局缓存安装包时使用的方法。</p>
<p>在 macOS 和 Linux 上默认为 <code>clone</code>（也称为写时复制），在 Windows 上默认为 <code>hardlink</code>。</p>
<p>警告：不建议使用 symlink 链接模式，因为它会在缓存与目标环境之间创建紧密耦合。例如，清除缓存（<code>uv cache clean</code>）会删除底层源文件，从而破坏所有已安装的包。请谨慎使用符号链接。</p>
<p>也可通过 <code>UV_LINK_MODE</code> 环境变量设置。</p><p>可选值：</p>
<ul>
<li><code>clone</code>:  将包从源克隆（即写时复制）到目标位置</li>
<li><code>copy</code>:  将包从源复制到目标位置</li>
<li><code>hardlink</code>:  将包从源硬链接到目标位置</li>
<li><code>symlink</code>:  将包从源符号链接到目标位置</li>
</ul></dd>
<dt id="uv-tool-run--managed-python"><a href="#uv-tool-run--managed-python"><code>--managed-python</code></a></dt><dd><p>要求使用由 uv 管理的 Python 版本 [env: UV_MANAGED_PYTHON=]</p>
<p>默认情况下，uv 优先使用由它管理的 Python 版本。但是，如果未安装由 uv 管理的 Python，它将使用系统 Python 版本。此选项禁用系统 Python 版本的使用。</p>
</dd>
<dt id="uv-tool-run--no-binary"><a href="#uv-tool-run--no-binary"><code>--no-binary</code></a></dt><dd><p>不要安装预构建的 wheel。</p>
<p>给定的包将从源代码构建并安装。解析器仍会使用预构建的 wheel（如果可用）来提取包元数据。</p>
<p>也可通过 <code>UV_NO_BINARY</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--no-binary-package"><a href="#uv-tool-run--no-binary-package"><code>--no-binary-package</code></a> <i>no-binary-package</i></dt><dd><p>不要为特定包安装预构建的 wheel [env: <code>UV_NO_BINARY_PACKAGE</code>=]</p>
</dd>
<dt id="uv-tool-run--no-build"><a href="#uv-tool-run--no-build"><code>--no-build</code></a></dt><dd><p>不要构建源代码分发版。</p>
<p>启用后，uv 将重用先前构建的源代码分发版对应的缓存 wheel，但需要构建源代码分发版的操作将以错误退出。第一方包（例如工作空间中的项目）仍会被构建。uv 仍会构建可编辑依赖项，并且其构建后端可能会执行任意 Python 代码。</p>
<p>也可通过 <code>UV_NO_BUILD</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--no-build-isolation"><a href="#uv-tool-run--no-build-isolation"><code>--no-build-isolation</code></a></dt><dd><p>构建源代码分发版时禁用隔离。</p>
<p>假定 PEP 518 指定的构建依赖项已安装。</p>
<p>也可通过 <code>UV_NO_BUILD_ISOLATION</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--no-build-isolation-package"><a href="#uv-tool-run--no-build-isolation-package"><code>--no-build-isolation-package</code></a> <i>no-build-isolation-package</i></dt><dd><p>为特定包构建源代码分发版时禁用隔离。</p>
<p>假定这些包由 PEP 518 指定的构建依赖项已安装。</p>
</dd>
<dt id="uv-tool-run--no-build-package"><a href="#uv-tool-run--no-build-package"><code>--no-build-package</code></a> <i>no-build-package</i></dt><dd><p>不要为特定包构建源代码分发版 [env: <code>UV_NO_BUILD_PACKAGE</code>=]</p>
<p>第一方包（例如工作空间中的项目）仍会被构建。</p>
</dd>
<dt id="uv-tool-run--no-cache"><a href="#uv-tool-run--no-cache"><code>--no-cache</code></a>, <code>--no-cache-dir</code>, <code>-n</code></dt><dd><p>避免读写缓存，而是在操作期间使用临时目录</p>
<p>也可通过 <code>UV_NO_CACHE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--no-config"><a href="#uv-tool-run--no-config"><code>--no-config</code></a></dt><dd><p>避免发现配置文件（<code>pyproject.toml</code>、<code>uv.toml</code>）。</p>
<p>通常，会在当前目录、父目录或用户配置目录中发现配置文件。</p>
<p>也可通过 <code>UV_NO_CONFIG</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--no-env-file"><a href="#uv-tool-run--no-env-file"><code>--no-env-file</code></a></dt><dd><p>避免从 <code>.env</code> 文件读取环境变量 [env: UV_NO_ENV_FILE=]</p>
</dd>
<dt id="uv-tool-run--no-index"><a href="#uv-tool-run--no-index"><code>--no-index</code></a></dt><dd><p>忽略注册表索引（例如 PyPI），转而依赖直接 URL 依赖项以及通过 <code>--find-links</code> 提供的依赖项</p>
</dd>
<dt id="uv-tool-run--no-managed-python"><a href="#uv-tool-run--no-managed-python"><code>--no-managed-python</code></a></dt><dd><p>禁用由 uv 管理的 Python 版本 [env: UV_NO_MANAGED_PYTHON=]</p>
<p>相反，uv 将在系统上搜索合适的 Python 版本。</p>
</dd>
<dt id="uv-tool-run--no-progress"><a href="#uv-tool-run--no-progress"><code>--no-progress</code></a></dt><dd><p>隐藏所有进度输出 [env: UV_NO_PROGRESS=]</p>
<p>例如旋转指示器或进度条。</p>
</dd>
<dt id="uv-tool-run--no-python-downloads"><a href="#uv-tool-run--no-python-downloads"><code>--no-python-downloads</code></a></dt><dd><p>禁用自动下载 Python。</p>
</dd>
<dt id="uv-tool-run--no-require-build-hashes"><a href="#uv-tool-run--no-require-build-hashes"><code>--no-require-build-hashes</code></a></dt><dd><p>不要求为每个构建依赖项提供哈希</p>
</dd>
<dt id="uv-tool-run--no-sources"><a href="#uv-tool-run--no-sources"><code>--no-sources</code></a></dt><dd><p>解析依赖项时忽略 <code>tool.uv.sources</code> 表。用于基于符合标准且可发布的包元数据进行锁定，而不是使用任何工作空间、Git、URL 或本地路径源。</p>
<p>也可通过 <code>UV_NO_SOURCES</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--no-sources-package"><a href="#uv-tool-run--no-sources-package"><code>--no-sources-package</code></a> <i>no-sources-package</i></dt><dd><p>不要为指定的包使用 <code>tool.uv.sources</code> 表中的源 [env: <code>UV_NO_SOURCES_PACKAGE</code>=]</p>
</dd>
<dt id="uv-tool-run--offline"><a href="#uv-tool-run--offline"><code>--offline</code></a></dt><dd><p>禁用网络访问 [env: UV_OFFLINE=]</p>
<p>禁用时，uv 将仅使用本地缓存的数据和本地可用的文件。</p>
</dd>
<dt id="uv-tool-run--overrides"><a href="#uv-tool-run--overrides"><code>--overrides</code></a>, <code>--override</code> <i>overrides</i></dt><dd><p>使用给定的 requirements 文件覆盖版本 [env: <code>UV_OVERRIDE</code>=]</p>
<p>覆盖文件是类似 <code>requirements.txt</code> 的文件，可强制安装特定版本的依赖项，无论任何组成包声明的依赖项如何，也无论这是否会被视为无效解析。</p>
<p>约束是<em>增量的</em>，即它们与组成包的依赖项合并；而覆盖是<em>绝对的</em>，即它们完全替换组成包的依赖项。</p>
</dd>
<dt id="uv-tool-run--prerelease"><a href="#uv-tool-run--prerelease"><code>--prerelease</code></a> <i>prerelease</i></dt><dd><p>考虑预发布版本时使用的策略。</p>
<p>默认情况下，uv 会优先选择稳定候选版本，只有在所有满足当前约束的稳定候选版本都被拒绝后，才回退到预发布版本（<code>if-necessary</code>）。</p>
<p>也可通过 <code>UV_PRERELEASE</code> 环境变量设置。</p><p>可选值：</p>
<ul>
<li><code>disallow</code>:  禁止所有预发布版本</li>
<li><code>allow</code>:  允许所有预发布版本</li>
<li><code>if-necessary</code>:  优先选择稳定版本，必要时回退到预发布版本</li>
<li><code>explicit</code>:  对带有显式预发布说明符的第一方包优先选择稳定版本，必要时回退到预发布版本。对所有其他包禁止预发布版本</li>
<li><code>if-necessary-or-explicit</code>:  <code>if-necessary</code> 的已弃用别名</li>
</ul></dd>
<dt id="uv-tool-run--prerelease-package"><a href="#uv-tool-run--prerelease-package"><code>--prerelease-package</code></a> <i>prerelease-package</i></dt><dd><p>为特定包考虑预发布版本时使用的策略。</p>
<p>接受 <code>PACKAGE=MODE</code> 格式的包-模式对，其中 <code>MODE</code> 是 <code>--prerelease</code> 接受的任何值。</p>
<p>可为不同的包多次提供。</p>
</dd>
<dt id="uv-tool-run--project"><a href="#uv-tool-run--project"><code>--project</code></a> <i>project</i></dt><dd><p>在给定目录中发现项目。</p>
<p>从项目根目录向上遍历目录树时，会发现所有 <code>pyproject.toml</code>、<code>uv.toml</code> 和 <code>.python-version</code> 文件，项目的虚拟环境（<code>.venv</code>）也是如此。</p>
<p>其他命令行参数（例如相对路径）将相对于当前工作目录解析。</p>
<p>若要完全更改工作目录，请参见 <code>--directory</code>。</p>
<p>此设置在 <code>uv pip</code> 接口中使用时无效。</p>
<p>也可通过 <code>UV_PROJECT</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--python"><a href="#uv-tool-run--python"><code>--python</code></a>, <code>-p</code> <i>python</i></dt><dd><p>用于构建运行环境的 Python 解释器。</p>
<p>有关 Python 发现和支持的请求格式的详细信息，请参见 <a href="#uv-python">uv python</a>。</p>
<p>也可通过 <code>UV_PYTHON</code> 环境变量设置。</p></dd>
<dt id="uv-tool-run--python-platform"><a href="#uv-tool-run--python-platform"><code>--python-platform</code></a> <i>python-platform</i></dt><dd><p>应为其安装依赖项的平台。</p>
<p>表示为“目标三元组”，即一个根据 CPU、供应商和操作系统名称描述目标平台的字符串，例如 <code>x86_64-unknown-linux-gnu</code> 或 <code>aarch64-apple-darwin</code>。</p>
<p>以 macOS（Darwin）为目标时，默认最低版本为 <code>13.0</code>。使用 <code>MACOSX_DEPLOYMENT_TARGET</code> 可指定不同的最低版本，例如 <code>14.0</code>。</p>
<p>以 iOS 为目标时，默认最低版本为 <code>13.0</code>。使用 <code>IPHONEOS_DEPLOYMENT_TARGET</code> 可指定不同的最低版本，例如 <code>14.0</code>。</p>
<p>以 Android 为目标时，默认最低 Android API 级别为 <code>24</code>。使用 <code>ANDROID_API_LEVEL</code> 可指定不同的最低版本，例如 <code>26</code>。</p>
<p>警告：指定后，uv 将选择与<em>目标</em>平台兼容的 wheel；因此，已安装的分发包可能与<em>当前</em>平台不兼容。相反，任何从源代码构建的分发包都可能与<em>目标</em>平台不兼容，因为它们将针对<em>当前</em>平台构建。<code>--python-platform</code> 选项适用于高级用例。</p>
<p>可选值：</p>
<ul>
<li><code>windows</code>:  <code>x86_64-pc-windows-msvc</code> 的别名，即 Windows 的默认目标</li>
<li><code>linux</code>:  <code>x86_64-unknown-linux-gnu</code> 的别名，即 Linux 的默认目标</li>
<li><code>macos</code>:  <code>aarch64-apple-darwin</code> 的别名，即 macOS 的默认目标</li>
<li><code>x86_64-pc-windows-msvc</code>:  64 位 x86 Windows 目标</li>
<li><code>aarch64-pc-windows-msvc</code>:  ARM64 Windows 目标</li>
<li><code>i686-pc-windows-msvc</code>:  32 位 x86 Windows 目标</li>
<li><code>x86_64-unknown-linux-gnu</code>:  x86 Linux 目标。等价于 <code>x86_64-manylinux_2_28</code></li>
<li><code>aarch64-apple-darwin</code>:  基于 ARM 的 macOS 目标，常见于 Apple Silicon 设备</li>
<li><code>x86_64-apple-darwin</code>:  x86 macOS 目标</li>
<li><code>aarch64-unknown-linux-gnu</code>:  ARM64 Linux 目标。等价于 <code>aarch64-manylinux_2_28</code></li>
<li><code>aarch64-unknown-linux-musl</code>:  ARM64 Linux 目标</li>
<li><code>x86_64-unknown-linux-musl</code>:  <code>x86_64</code> Linux 目标</li>
<li><code>riscv64-unknown-linux</code>:  RISCV64 Linux 目标</li>
<li><code>x86_64-manylinux2014</code>:  用于 <code>manylinux2014</code> 平台的 <code>x86_64</code> 目标。等价于 <code>x86_64-manylinux_2_17</code></li>
<li><code>x86_64-manylinux_2_17</code>:  用于 <code>manylinux_2_17</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_28</code>:  用于 <code>manylinux_2_28</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_31</code>:  用于 <code>manylinux_2_31</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_32</code>:  用于 <code>manylinux_2_32</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_33</code>:  用于 <code>manylinux_2_33</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_34</code>:  用于 <code>manylinux_2_34</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_35</code>:  用于 <code>manylinux_2_35</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_36</code>:  用于 <code>manylinux_2_36</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_37</code>:  用于 <code>manylinux_2_37</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_38</code>:  用于 <code>manylinux_2_38</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_39</code>:  用于 <code>manylinux_2_39</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_40</code>:  用于 <code>manylinux_2_40</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>aarch64-manylinux2014</code>:  用于 <code>manylinux2014</code> 平台的 ARM64 目标。等价于 <code>aarch64-manylinux_2_17</code></li>
<li><code>aarch64-manylinux_2_17</code>:  用于 <code>manylinux_2_17</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_28</code>:  用于 <code>manylinux_2_28</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_31</code>:  用于 <code>manylinux_2_31</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_32</code>:  用于 <code>manylinux_2_32</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_33</code>:  用于 <code>manylinux_2_33</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_34</code>:  用于 <code>manylinux_2_34</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_35</code>:  用于 <code>manylinux_2_35</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_36</code>:  用于 <code>manylinux_2_36</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_37</code>:  用于 <code>manylinux_2_37</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_38</code>:  用于 <code>manylinux_2_38</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_39</code>:  用于 <code>manylinux_2_39</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_40</code>:  用于 <code>manylinux_2_40</code> 平台的 ARM64 目标</li>
<li><code>aarch64-linux-android</code>:  ARM64 Android 目标</li>
<li><code>x86_64-linux-android</code>:  <code>x86_64</code> Android 目标</li>
<li><code>wasm32-pyodide2024</code>:  使用 Pyodide 2024 平台的 wasm32 目标。适用于 Python 3.12。参见 <a href="https://pyodide.org/en/stable/development/abi/312.html">https://pyodide.org/en/stable/development/abi/312.html</a></li>
<li><code>wasm32-pyodide2025</code>:  使用 Pyodide 2025 平台的 wasm32 目标。适用于 Python 3.13。参见 <a href="https://pyodide.org/en/stable/development/abi/313.html">https://pyodide.org/en/stable/development/abi/313.html</a></li>
<li><code>wasm32-pyemscripten_2026_0</code>:  使用 <code>pyemscripten_2026_0</code> 平台的 wasm32 目标。适用于 Python 3.14。参见 <a href="https://pyodide.org/en/stable/development/abi/314.html">https://pyodide.org/en/stable/development/abi/314.html</a></li>
<li><code>arm64-apple-ios</code>:  iOS 设备的 ARM64 目标</li>
<li><code>arm64-apple-ios-simulator</code>:  iOS 模拟器的 ARM64 目标</li>
<li><code>x86_64-apple-ios-simulator</code>:  iOS 模拟器的 <code>x86_64</code> 目标</li>
</ul></dd>
<dt id="uv-tool-run--quiet"><a href="#uv-tool-run--quiet"><code>--quiet</code></a>, <code>-q</code></dt><dd><p>使用静默输出。</p>
<p>重复使用此选项（例如 <code>-qq</code>）将启用静默模式，在该模式下 uv 不会向 stdout 写入任何输出。</p>
</dd>
<dt id="uv-tool-run--refresh"><a href="#uv-tool-run--refresh"><code>--refresh</code></a></dt><dd><p>刷新所有缓存数据</p>
</dd>
<dt id="uv-tool-run--refresh-package"><a href="#uv-tool-run--refresh-package"><code>--refresh-package</code></a> <i>refresh-package</i></dt><dd><p>刷新特定包的缓存数据</p>
</dd>
<dt id="uv-tool-run--reinstall"><a href="#uv-tool-run--reinstall"><code>--reinstall</code></a>, <code>--force-reinstall</code></dt><dd><p>重新安装所有包，无论它们是否已安装。隐含 <code>--refresh</code></p>
</dd>
<dt id="uv-tool-run--reinstall-package"><a href="#uv-tool-run--reinstall-package"><code>--reinstall-package</code></a> <i>reinstall-package</i></dt><dd><p>重新安装特定包，无论其是否已安装。隐含 <code>--refresh-package</code></p>
</dd>
<dt id="uv-tool-run--require-build-hashes"><a href="#uv-tool-run--require-build-hashes"><code>--require-build-hashes</code></a></dt><dd><p>要求为所有构建依赖项提供哈希。</p>
<p>哈希可通过 <code>tool.uv.build-constraint-dependencies</code> 提供，或通过 <code>build-system.requires</code> 中的 URL 片段（例如 <code>#sha256=...</code>）提供。这不要求为运行时依赖项提供哈希。</p>
<p>这与 <code>--require-hashes</code> 是分开的：对于 <code>uv pip</code> 安装，该选项适用于运行时依赖项；对于 <code>uv build</code>，它适用于命令行构建约束。</p>
<p>当 uv 使用其内置的 <code>uv_build</code> 后端时，不需要哈希，因为它是 uv 可执行文件的一部分。禁用构建隔离时，构建依赖项必须已安装，且不检查其哈希。</p>
</dd>
<dt id="uv-tool-run--resolution"><a href="#uv-tool-run--resolution"><code>--resolution</code></a> <i>resolution</i></dt><dd><p>为给定包需求在不同兼容版本之间进行选择时使用的策略。</p>
<p>默认情况下，uv 将使用每个包的最新兼容版本（<code>highest</code>）。</p>
<p>也可通过 <code>UV_RESOLUTION</code> 环境变量设置。</p><p>可选值：</p>
<ul>
<li><code>highest</code>:  解析每个包的最高兼容版本</li>
<li><code>lowest</code>:  解析每个包的最低兼容版本</li>
<li><code>lowest-direct</code>:  解析所有直接依赖项的最低兼容版本，以及所有传递依赖项的最高兼容版本</li>
</ul></dd>
<dt id="uv-tool-run--system-certs"><a href="#uv-tool-run--system-certs"><code>--system-certs</code></a></dt><dd><p>是否从平台的原生证书存储加载 TLS 证书 [env: UV_SYSTEM_CERTS=]</p>
<p>默认情况下，uv 使用内置的 Mozilla 根证书，这提高了可移植性和性能（尤其是在 macOS 上）。</p>
<p>但是，在某些情况下，你可能希望使用平台的原生证书存储，尤其是当你依赖系统证书存储中包含的企业信任根（例如用于强制代理）时。</p>
</dd>
<dt id="uv-tool-run--torch-backend"><a href="#uv-tool-run--torch-backend"><code>--torch-backend</code></a> <i>torch-backend</i></dt><dd><p>获取 PyTorch 生态系统中的包时使用的后端（例如 <code>cpu</code>、<code>cu126</code> 或 <code>auto</code>）</p>
<p>设置后，uv 将忽略为 PyTorch 生态系统中的包配置的索引 URL，转而使用所定义的后端。</p>
<p>例如，设置为 <code>cpu</code> 时，uv 将使用仅 CPU 的 PyTorch 索引；设置为 <code>cu126</code> 时，uv 将使用适用于 CUDA 12.6 的 PyTorch 索引。</p>
<p><code>auto</code> 模式将尝试根据当前安装的 CUDA 驱动程序检测合适的 PyTorch 索引。</p>
<p>此选项处于预览阶段，未来任何版本都可能发生变化。</p>
<p>也可通过 <code>UV_TORCH_BACKEND</code> 环境变量设置。</p><p>可选值：</p>
<ul>
<li><code>auto</code>:  根据操作系统和 CUDA 驱动程序版本选择适当的 PyTorch 索引</li>
<li><code>cpu</code>:  使用仅 CPU 的 PyTorch 索引</li>
<li><code>cu132</code>:  使用适用于 CUDA 13.2 的 PyTorch 索引</li>
<li><code>cu130</code>:  使用适用于 CUDA 13.0 的 PyTorch 索引</li>
<li><code>cu129</code>:  使用适用于 CUDA 12.9 的 PyTorch 索引</li>
<li><code>cu128</code>:  使用适用于 CUDA 12.8 的 PyTorch 索引</li>
<li><code>cu126</code>:  使用适用于 CUDA 12.6 的 PyTorch 索引</li>
<li><code>cu125</code>:  使用适用于 CUDA 12.5 的 PyTorch 索引</li>
<li><code>cu124</code>:  使用适用于 CUDA 12.4 的 PyTorch 索引</li>
<li><code>cu123</code>:  使用适用于 CUDA 12.3 的 PyTorch 索引</li>
<li><code>cu122</code>:  使用适用于 CUDA 12.2 的 PyTorch 索引</li>
<li><code>cu121</code>:  使用适用于 CUDA 12.1 的 PyTorch 索引</li>
<li><code>cu120</code>:  使用适用于 CUDA 12.0 的 PyTorch 索引</li>
<li><code>cu118</code>:  使用适用于 CUDA 11.8 的 PyTorch 索引</li>
<li><code>cu117</code>:  使用适用于 CUDA 11.7 的 PyTorch 索引</li>
<li><code>cu116</code>:  使用适用于 CUDA 11.6 的 PyTorch 索引</li>
<li><code>cu115</code>:  使用适用于 CUDA 11.5 的 PyTorch 索引</li>
<li><code>cu114</code>:  使用适用于 CUDA 11.4 的 PyTorch 索引</li>
<li><code>cu113</code>:  使用适用于 CUDA 11.3 的 PyTorch 索引</li>
<li><code>cu112</code>:  使用适用于 CUDA 11.2 的 PyTorch 索引</li>
<li><code>cu111</code>:  使用适用于 CUDA 11.1 的 PyTorch 索引</li>
<li><code>cu110</code>:  使用适用于 CUDA 11.0 的 PyTorch 索引</li>
<li><code>cu102</code>:  使用适用于 CUDA 10.2 的 PyTorch 索引</li>
<li><code>cu101</code>:  使用适用于 CUDA 10.1 的 PyTorch 索引</li>
<li><code>cu100</code>:  使用适用于 CUDA 10.0 的 PyTorch 索引</li>
<li><code>cu92</code>:  使用适用于 CUDA 9.2 的 PyTorch 索引</li>
<li><code>cu91</code>:  使用适用于 CUDA 9.1 的 PyTorch 索引</li>
<li><code>cu90</code>:  使用适用于 CUDA 9.0 的 PyTorch 索引</li>
<li><code>cu80</code>:  使用适用于 CUDA 8.0 的 PyTorch 索引</li>
<li><code>rocm7.2</code>:  使用适用于 ROCm 7.2 的 PyTorch 索引</li>
<li><code>rocm7.1</code>:  使用适用于 ROCm 7.1 的 PyTorch 索引</li>
<li><code>rocm7.0</code>:  使用适用于 ROCm 7.0 的 PyTorch 索引</li>
<li><code>rocm6.4</code>:  使用适用于 ROCm 6.4 的 PyTorch 索引</li>
<li><code>rocm6.3</code>:  使用适用于 ROCm 6.3 的 PyTorch 索引</li>
<li><code>rocm6.2.4</code>:  使用适用于 ROCm 6.2.4 的 PyTorch 索引</li>
<li><code>rocm6.2</code>:  使用适用于 ROCm 6.2 的 PyTorch 索引</li>
<li><code>rocm6.1</code>:  使用适用于 ROCm 6.1 的 PyTorch 索引</li>
<li><code>rocm6.0</code>:  使用适用于 ROCm 6.0 的 PyTorch 索引</li>
<li><code>rocm5.7</code>:  使用适用于 ROCm 5.7 的 PyTorch 索引</li>
<li><code>rocm5.6</code>:  使用适用于 ROCm 5.6 的 PyTorch 索引</li>
<li><code>rocm5.5</code>:  使用适用于 ROCm 5.5 的 PyTorch 索引</li>
<li><code>rocm5.4.2</code>:  使用适用于 ROCm 5.4.2 的 PyTorch 索引</li>
<li><code>rocm5.4</code>:  使用适用于 ROCm 5.4 的 PyTorch 索引</li>
<li><code>rocm5.3</code>:  使用适用于 ROCm 5.3 的 PyTorch 索引</li>
<li><code>rocm5.2</code>:  使用适用于 ROCm 5.2 的 PyTorch 索引</li>
<li><code>rocm5.1.1</code>:  使用适用于 ROCm 5.1.1 的 PyTorch 索引</li>
<li><code>rocm4.2</code>:  使用适用于 ROCm 4.2 的 PyTorch 索引</li>
<li><code>rocm4.1</code>:  使用适用于 ROCm 4.1 的 PyTorch 索引</li>
<li><code>rocm4.0.1</code>:  使用适用于 ROCm 4.0.1 的 PyTorch 索引</li>
<li><code>xpu</code>:  使用适用于 Intel XPU 的 PyTorch 索引</li>
</ul></dd>
<dt id="uv-tool-run--upgrade"><a href="#uv-tool-run--upgrade"><code>--upgrade</code></a>, <code>-U</code></dt><dd><p>允许升级包，并忽略任何现有输出文件中固定的版本。隐含 <code>--refresh</code></p>
</dd>
<dt id="uv-tool-run--upgrade-group"><a href="#uv-tool-run--upgrade-group"><code>--upgrade-group</code></a> <i>upgrade-group</i></dt><dd><p>允许升级依赖项组中的所有包，并忽略任何现有输出文件中固定的版本</p>
</dd>
<dt id="uv-tool-run--upgrade-package"><a href="#uv-tool-run--upgrade-package"><code>--upgrade-package</code></a>, <code>-P</code> <i>upgrade-package</i></dt><dd><p>允许升级特定包，并忽略任何现有输出文件中固定的版本。隐含 <code>--refresh-package</code></p>
</dd>
<dt id="uv-tool-run--verbose"><a href="#uv-tool-run--verbose"><code>--verbose</code></a>, <code>-v</code></dt><dd><p>使用详细输出。</p>
<p>你可以使用 <code>RUST_LOG</code> 环境变量配置细粒度日志记录。（<a href="https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives">https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives</a>）</p>
</dd>
<dt id="uv-tool-run--with"><a href="#uv-tool-run--with"><code>--with</code></a>, <code>-w</code> <i>with</i></dt><dd><p>在已安装给定包的情况下运行</p>
</dd>
<dt id="uv-tool-run--with-editable"><a href="#uv-tool-run--with-editable"><code>--with-editable</code></a> <i>with-editable</i></dt><dd><p>在给定包以可编辑模式安装的情况下运行</p>
<p>在项目中使用时，这些依赖项将在单独的临时环境中叠加在 uv 工具的环境之上。这些依赖项允许与所指定的依赖项冲突。</p>
</dd>
<dt id="uv-tool-run--with-requirements"><a href="#uv-tool-run--with-requirements"><code>--with-requirements</code></a> <i>with-requirements</i></dt><dd><p>在安装给定文件中列出的包的情况下运行。</p>
<p>支持以下格式：<code>requirements.txt</code>、带内联元数据的 <code>.py</code> 文件，以及 <code>pylock.toml</code>。</p>
</dd>
</dl>

### uv tool install
安装由 Python 包提供的命令。

包会被安装到 uv 工具目录中的隔离虚拟环境。可执行文件会链接到工具可执行文件目录；该目录根据 XDG 标准确定，可通过 `uv tool dir --bin` 获取。

如果该工具之前已安装，通常会替换现有工具。

<h3 class="cli-reference">用法</h3>

```
uv tool install [OPTIONS] <PACKAGE>
```

<h3 class="cli-reference">参数</h3>

<dl class="cli-reference">
<dt id="uv-tool-install--package"><a href="#uv-tool-install--package"><code>PACKAGE</code></a></dt><dd><p>要从中安装命令的包</p>
</dd>
</dl>

<h3 class="cli-reference">选项</h3>

<dl class="cli-reference">
<dt id="uv-tool-install--allow-insecure-host"><a href="#uv-tool-install--allow-insecure-host"><code>--allow-insecure-host</code></a>, <code>--trusted-host</code> <i>allow-insecure-host</i></dt><dd><p>允许与主机建立不安全的连接。</p>
<p>可以多次提供。</p>
<p>接受以下任一形式：主机名（例如 <code>localhost</code>）、主机-端口对（例如 <code>localhost:8080</code>），或 URL（例如 <code>https://localhost</code>）。</p>
<p>警告：此列表中的主机将不会通过系统的证书存储进行验证。仅应在来源经过验证的安全网络中使用 <code>--allow-insecure-host</code>，因为它会绕过 SSL 验证，可能使你面临 MITM 攻击。</p>
<p>也可以通过 <code>UV_INSECURE_HOST</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--build-constraints"><a href="#uv-tool-install--build-constraints"><code>--build-constraints</code></a>, <code>--build-constraint</code>, <code>-b</code> <i>build-constraints</i></dt><dd><p>在构建源代码分发版时，使用给定的 requirements 文件约束构建依赖项 [env: <code>UV_BUILD_CONSTRAINT</code>=]</p>
<p>约束文件是类似 <code>requirements.txt</code> 的文件，仅控制所安装依赖项的<em>版本</em>。但是，将某个包加入约束文件<em>不会</em>触发该包的安装。</p>
</dd>
<dt id="uv-tool-install--cache-dir"><a href="#uv-tool-install--cache-dir"><code>--cache-dir</code></a> <i>cache-dir</i></dt><dd><p>缓存目录的路径。</p>
<p>在 macOS 和 Linux 上默认为 <code>$XDG_CACHE_HOME/uv</code> 或 <code>$HOME/.cache/uv</code>，在 Windows 上默认为 <code>%LOCALAPPDATA%\uv\cache</code>。</p>
<p>要查看缓存目录的位置，请运行 <code>uv cache dir</code>。</p>
<p>也可以通过 <code>UV_CACHE_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--color"><a href="#uv-tool-install--color"><code>--color</code></a> <i>color-choice</i></dt><dd><p>控制输出中颜色的使用。</p>
<p>默认情况下，uv 会在写入终端时自动检测是否支持颜色。</p>
<p>可能的值：</p>
<ul>
<li><code>auto</code>:  仅在输出到支持颜色的终端或 TTY 时启用彩色输出</li>
<li><code>always</code>:  无论检测到的环境如何都启用彩色输出</li>
<li><code>never</code>:  禁用彩色输出</li>
</ul></dd>
<dt id="uv-tool-install--compile-bytecode"><a href="#uv-tool-install--compile-bytecode"><code>--compile-bytecode</code></a>, <code>--compile</code></dt><dd><p>安装后将 Python 文件编译为字节码。</p>
<p>默认情况下，uv 不会将 Python（<code>.py</code>）文件编译为字节码（<code>__pycache__/*.pyc</code>）；而是在首次导入模块时延迟执行编译。对于启动时间至关重要的用例（例如 CLI 应用和 Docker 容器），可以启用此选项，以更长的安装时间换取更快的启动时间。</p>
<p>启用后，安装操作（例如 <code>uv pip install</code>）将编译已安装或重新安装的 Python 文件。执行同步操作的命令（例如 <code>uv sync</code> 或 <code>uv run</code>）将处理整个 site-packages 目录，包括未被修改的包。</p>
<p>也可以通过 <code>UV_COMPILE_BYTECODE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--config-file"><a href="#uv-tool-install--config-file"><code>--config-file</code></a> <i>config-file</i></dt><dd><p>用于配置的 <code>uv.toml</code> 文件的路径。</p>
<p>虽然 uv 配置可以包含在 <code>pyproject.toml</code> 文件中，但在当前上下文中不允许这样做。</p>
<p>也可以通过 <code>UV_CONFIG_FILE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--config-setting"><a href="#uv-tool-install--config-setting"><code>--config-setting</code></a>, <code>--config-settings</code>, <code>-C</code> <i>config-setting</i></dt><dd><p>传递给 PEP 517 构建后端的设置，以 <code>KEY=VALUE</code> 对的形式指定</p>
</dd>
<dt id="uv-tool-install--config-settings-package"><a href="#uv-tool-install--config-settings-package"><code>--config-settings-package</code></a>, <code>--config-settings-package</code> <i>config-settings-package</i></dt><dd><p>为特定包传递给 PEP 517 构建后端的设置，以 <code>PACKAGE:KEY=VALUE</code> 对的形式指定</p>
</dd>
<dt id="uv-tool-install--constraints"><a href="#uv-tool-install--constraints"><code>--constraints</code></a>, <code>--constraint</code>, <code>-c</code> <i>constraints</i></dt><dd><p>使用给定的 requirements 文件约束版本 [env: <code>UV_CONSTRAINT</code>=]</p>
<p>约束文件是类似 <code>requirements.txt</code> 的文件，仅控制所安装依赖项的<em>版本</em>。但是，将某个包加入约束文件<em>不会</em>触发该包的安装。</p>
<p>这等价于 pip 的 <code>--constraint</code> 选项。</p>
</dd>
<dt id="uv-tool-install--default-index"><a href="#uv-tool-install--default-index"><code>--default-index</code></a> <i>default-index</i></dt><dd><p>默认的包索引（默认：<a href="https://pypi.org/simple">https://pypi.org/simple</a>）。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或者以相同格式布局的本地目录。</p>
<p>通过此标志指定的索引的优先级低于通过 <code>--index</code> 标志指定的所有其他索引。</p>
<p>在 <code>uv.toml</code> 或 <code>pyproject.toml</code> 中配置的索引可以按名称选择。启用 <code>index-by-name</code> 预览功能可优先使用索引名称而不是相对路径。</p>
<p>也可以通过 <code>UV_DEFAULT_INDEX</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--directory"><a href="#uv-tool-install--directory"><code>--directory</code></a> <i>directory</i></dt><dd><p>在运行命令之前切换到给定目录。</p>
<p>相对路径将以给定目录为基准进行解析。</p>
<p>如果只想更改项目根目录，请参阅 <code>--project</code>。</p>
<p>也可以通过 <code>UV_WORKING_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--editable"><a href="#uv-tool-install--editable"><code>--editable</code></a>, <code>-e</code></dt><dd><p>以可编辑模式安装目标包，这样对包源码目录的更改无需重新安装即可生效</p>
</dd>
<dt id="uv-tool-install--exclude-newer"><a href="#uv-tool-install--exclude-newer"><code>--exclude-newer</code></a> <i>exclude-newer</i></dt><dd><p>将候选包限制为在给定日期之前上传的包。</p>
<p>该日期会与每个分发产物的上传时间（即每个文件上传到包索引的时间）进行比较，而不是与包版本的发布日期进行比较。</p>
<p>接受 RFC 3339 时间戳（例如 <code>2006-12-02T02:07:43Z</code>）、相同格式的本地日期（例如 <code>2006-12-02</code>，根据系统配置的时区解析）、“友好”的时长（例如 <code>24 hours</code>、<code>1 week</code>、<code>30 days</code>），或 ISO 8601 时长（例如 <code>PT24H</code>、<code>P7D</code>、<code>P30D</code>）。</p>
<p>时长不考虑本地时区的语义，而是始终解析为固定的秒数，假设一天为 24 小时（例如忽略 DST 转换）。不允许使用月和年等日历单位。</p>
<p>使用 <code>false</code> 禁用 <code>exclude-newer</code>。</p>
<p>也可以通过 <code>UV_EXCLUDE_NEWER</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--exclude-newer-package"><a href="#uv-tool-install--exclude-newer-package"><code>--exclude-newer-package</code></a> <i>exclude-newer-package</i></dt><dd><p>将特定包的候选包限制为在给定日期之前上传的包。</p>
<p>接受格式为 <code>PACKAGE=DATE</code> 的包-日期对，其中 <code>DATE</code> 是 RFC 3339 时间戳（例如 <code>2006-12-02T02:07:43Z</code>）、相同格式的本地日期（例如 <code>2006-12-02</code>，根据系统配置的时区解析）、“友好”的时长（例如 <code>24 hours</code>、<code>1 week</code>、<code>30 days</code>），或 ISO 8601 时长（例如 <code>PT24H</code>、<code>P7D</code>、<code>P30D</code>）。</p>
<p>时长不考虑本地时区的语义，而是始终解析为固定的秒数，假设一天为 24 小时（例如忽略 DST 转换）。不允许使用月和年等日历单位。</p>
<p>可以为不同的包多次提供。</p>
</dd>
<dt id="uv-tool-install--excludes"><a href="#uv-tool-install--excludes"><code>--excludes</code></a>, <code>--exclude</code> <i>excludes</i></dt><dd><p>使用给定的 requirements 文件从解析中排除包 [env: <code>UV_EXCLUDE</code>=]</p>
<p>排除文件是类似 <code>requirements.txt</code> 的文件，用于指定要从解析中排除的包。当某个包被排除时，它将从依赖项列表中完全省略，并且在解析阶段其自身的依赖项将被忽略。排除是无条件的，因为依赖项说明符和标记会被忽略；所提供的文件中列出的任何包都将从所有解析出的环境中省略。</p>
</dd>
<dt id="uv-tool-install--extra-index-url"><a href="#uv-tool-install--extra-index-url"><code>--extra-index-url</code></a> <i>extra-index-url</i></dt><dd><p>（已弃用：请改用 <code>--index</code>）除 <code>--index-url</code> 之外要使用的额外包索引 URL。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或者以相同格式布局的本地目录。</p>
<p>通过此标志提供的所有索引都优先于由 <code>--index-url</code> 指定的索引（默认为 PyPI）。当提供多个 <code>--extra-index-url</code> 标志时，较早的值优先。</p>
<p>也可以通过 <code>UV_EXTRA_INDEX_URL</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--find-links"><a href="#uv-tool-install--find-links"><code>--find-links</code></a>, <code>-f</code> <i>find-links</i></dt><dd><p>除注册表索引中找到的候选分发包之外，还要搜索的位置。</p>
<p>如果是路径，目标必须是一个目录，其顶层包含以 wheel 文件（<code>.whl</code>）或源代码分发版（例如 <code>.tar.gz</code> 或 <code>.zip</code>）形式提供的包。</p>
<p>如果是 URL，该页面必须包含指向符合上述格式的包文件的平铺链接列表。</p>
<p>也可以通过 <code>UV_FIND_LINKS</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--force"><a href="#uv-tool-install--force"><code>--force</code></a></dt><dd><p>强制安装该工具。</p>
<p>将重新创建该工具的任何现有环境，并替换可执行文件目录中任何同名的现有入口点。</p>
</dd>
<dt id="uv-tool-install--fork-strategy"><a href="#uv-tool-install--fork-strategy"><code>--fork-strategy</code></a> <i>fork-strategy</i></dt><dd><p>在跨 Python 版本和平台为给定包选择多个版本时使用的策略。</p>
<p>默认情况下，uv 会优化为每个支持的 Python 版本（<code>requires-python</code>）选择每个包的最新版本，同时尽量减少跨平台选择的版本数量。</p>
<p>在 <code>fewest</code> 下，uv 将最小化每个包所选版本的数量，优先选择与更广泛支持的 Python 版本或平台兼容的较旧版本。</p>
<p>也可以通过 <code>UV_FORK_STRATEGY</code> 环境变量设置。</p><p>可能的值：</p>
<ul>
<li><code>fewest</code>:  优化为每个包选择最少数量的版本。如果较旧版本与更广泛的受支持 Python 版本或平台兼容，则可能优先选择较旧版本</li>
<li><code>requires-python</code>:  优化为每个受支持的 Python 版本选择每个包的最新受支持版本</li>
</ul></dd>
<dt id="uv-tool-install--help"><a href="#uv-tool-install--help"><code>--help</code></a>, <code>-h</code></dt><dd><p>显示此命令的简明帮助</p>
</dd>
<dt id="uv-tool-install--index"><a href="#uv-tool-install--index"><code>--index</code></a> <i>index</i></dt><dd><p>解析依赖项时要使用的索引，作为默认索引的补充。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或者以相同格式布局的本地目录。</p>
<p>通过此标志提供的所有索引都优先于由 <code>--default-index</code> 指定的索引（默认为 PyPI）。当提供多个 <code>--index</code> 标志时，较早的值优先。</p>
<p>在 <code>uv.toml</code> 或 <code>pyproject.toml</code> 中配置的索引可以按名称选择。启用 <code>index-by-name</code> 预览功能可优先使用索引名称而不是相对路径。</p>
<p>在 Unix 上可以使用 <code>./</code> 或 <code>../</code>，在 Windows 上可以使用 <code>.\\</code>、<code>..\\</code>、<code>./</code> 或 <code>../</code> 来区分相对路径与索引名称。</p>
<p>也可以通过 <code>UV_INDEX</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--index-strategy"><a href="#uv-tool-install--index-strategy"><code>--index-strategy</code></a> <i>index-strategy</i></dt><dd><p>在针对多个索引 URL 进行解析时使用的策略。</p>
<p>默认情况下，uv 会在找到给定包的第一个索引处停止，并将解析限制为该第一个索引中存在的包（<code>first-index</code>）。这可以防止“依赖项混淆”攻击，即攻击者将同名恶意包上传到另一个索引。</p>
<p>也可以通过 <code>UV_INDEX_STRATEGY</code> 环境变量设置。</p><p>可能的值：</p>
<ul>
<li><code>first-index</code>:  仅使用第一个返回与给定包名匹配的索引的结果</li>
<li><code>unsafe-first-match</code>:  在所有索引中搜索每个包名，先穷尽第一个索引中的版本，然后再转到下一个索引</li>
<li><code>unsafe-best-match</code>:  在所有索引中搜索每个包名，优先选择找到的“最佳”版本。如果某个包版本出现在多个索引中，则只查看第一个索引中的条目</li>
</ul></dd>
<dt id="uv-tool-install--index-url"><a href="#uv-tool-install--index-url"><code>--index-url</code></a>, <code>-i</code> <i>index-url</i></dt><dd><p>（已弃用：请改用 <code>--default-index</code>）Python 包索引的 URL（默认：<a href="https://pypi.org/simple">https://pypi.org/simple</a>）。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或者以相同格式布局的本地目录。</p>
<p>通过此标志指定的索引的优先级低于通过 <code>--extra-index-url</code> 标志指定的所有其他索引。</p>
<p>也可以通过 <code>UV_INDEX_URL</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--keyring-provider"><a href="#uv-tool-install--keyring-provider"><code>--keyring-provider</code></a> <i>keyring-provider</i></dt><dd><p>尝试使用 <code>keyring</code> 对索引 URL 进行身份验证。</p>
<p>目前仅支持 <code>--keyring-provider subprocess</code>，它配置 uv 使用 <code>keyring</code> CLI 来处理身份验证。</p>
<p>默认为 <code>disabled</code>。</p>
<p>也可以通过 <code>UV_KEYRING_PROVIDER</code> 环境变量设置。</p><p>可能的值：</p>
<ul>
<li><code>disabled</code>:  不使用 keyring 查找凭据</li>
<li><code>subprocess</code>:  使用 <code>keyring</code> 命令查找凭据</li>
</ul></dd>
<dt id="uv-tool-install--lfs"><a href="#uv-tool-install--lfs"><code>--lfs</code></a></dt><dd><p>从 Git 添加依赖项时是否使用 Git LFS</p>
</dd>
<dt id="uv-tool-install--link-mode"><a href="#uv-tool-install--link-mode"><code>--link-mode</code></a> <i>link-mode</i></dt><dd><p>从全局缓存安装包时使用的方法。</p>
<p>在 macOS 和 Linux 上默认为 <code>clone</code>（也称为写时复制），在 Windows 上默认为 <code>hardlink</code>。</p>
<p>警告：不建议使用符号链接链接模式，因为它会在缓存与目标环境之间建立紧密耦合。例如，清除缓存（<code>uv cache clean</code>）会因删除底层源文件而导致所有已安装的包无法使用。请谨慎使用符号链接。</p>
<p>也可以通过 <code>UV_LINK_MODE</code> 环境变量设置。</p><p>可能的值：</p>
<ul>
<li><code>clone</code>:  从源克隆（即写时复制）包到目标位置</li>
<li><code>copy</code>:  从源复制包到目标位置</li>
<li><code>hardlink</code>:  从源硬链接包到目标位置</li>
<li><code>symlink</code>:  从源符号链接包到目标位置</li>
</ul></dd>
<dt id="uv-tool-install--managed-python"><a href="#uv-tool-install--managed-python"><code>--managed-python</code></a></dt><dd><p>要求使用 uv 管理的 Python 版本 [env: UV_MANAGED_PYTHON=]</p>
<p>默认情况下，uv 优先使用它管理的 Python 版本。但是，如果未安装 uv 管理的 Python，则它会使用系统 Python 版本。此选项禁用系统 Python 版本的使用。</p>
</dd>
<dt id="uv-tool-install--no-binary"><a href="#uv-tool-install--no-binary"><code>--no-binary</code></a></dt><dd><p>不要安装预构建的 wheel。</p>
<p>给定的包将从源代码构建并安装。如果可用，解析器仍会使用预构建的 wheel 来提取包元数据。</p>
<p>也可以通过 <code>UV_NO_BINARY</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--no-binary-package"><a href="#uv-tool-install--no-binary-package"><code>--no-binary-package</code></a> <i>no-binary-package</i></dt><dd><p>不为特定包安装预构建的 wheel [env: <code>UV_NO_BINARY_PACKAGE</code>=]</p>
</dd>
<dt id="uv-tool-install--no-build"><a href="#uv-tool-install--no-build"><code>--no-build</code></a></dt><dd><p>不要构建源代码分发版。</p>
<p>启用后，uv 将重用之前构建源代码分发版时缓存的 wheel，但需要构建源代码分发版的操作将以错误退出。第一方包（例如工作空间中的项目）仍会被构建。uv 也仍会构建可编辑依赖项，并且它们的构建后端可能会运行任意 Python 代码。</p>
<p>也可以通过 <code>UV_NO_BUILD</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--no-build-isolation"><a href="#uv-tool-install--no-build-isolation"><code>--no-build-isolation</code></a></dt><dd><p>构建源代码分发版时禁用隔离。</p>
<p>假定 PEP 518 指定的构建依赖项已经安装。</p>
<p>也可以通过 <code>UV_NO_BUILD_ISOLATION</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--no-build-isolation-package"><a href="#uv-tool-install--no-build-isolation-package"><code>--no-build-isolation-package</code></a> <i>no-build-isolation-package</i></dt><dd><p>为特定包构建源代码分发版时禁用隔离。</p>
<p>假定这些包的 PEP 518 指定的构建依赖项已经安装。</p>
</dd>
<dt id="uv-tool-install--no-build-package"><a href="#uv-tool-install--no-build-package"><code>--no-build-package</code></a> <i>no-build-package</i></dt><dd><p>不为特定包构建源代码分发版 [env: <code>UV_NO_BUILD_PACKAGE</code>=]</p>
<p>第一方包（例如工作空间中的项目）仍会被构建。</p>
</dd>
<dt id="uv-tool-install--no-cache"><a href="#uv-tool-install--no-cache"><code>--no-cache</code></a>, <code>--no-cache-dir</code>, <code>-n</code></dt><dd><p>避免读取或写入缓存，而是在操作期间使用临时目录</p>
<p>也可以通过 <code>UV_NO_CACHE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--no-config"><a href="#uv-tool-install--no-config"><code>--no-config</code></a></dt><dd><p>避免发现配置文件（<code>pyproject.toml</code>、<code>uv.toml</code>）。</p>
<p>通常，配置文件会在当前目录、父目录或用户配置目录中发现。</p>
<p>也可以通过 <code>UV_NO_CONFIG</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--no-index"><a href="#uv-tool-install--no-index"><code>--no-index</code></a></dt><dd><p>忽略注册表索引（例如 PyPI），转而依赖直接 URL 依赖项以及通过 <code>--find-links</code> 提供的依赖项</p>
</dd>
<dt id="uv-tool-install--no-managed-python"><a href="#uv-tool-install--no-managed-python"><code>--no-managed-python</code></a></dt><dd><p>禁用 uv 管理的 Python 版本 [env: UV_NO_MANAGED_PYTHON=]</p>
<p>相反，uv 会在系统上搜索合适的 Python 版本。</p>
</dd>
<dt id="uv-tool-install--no-progress"><a href="#uv-tool-install--no-progress"><code>--no-progress</code></a></dt><dd><p>隐藏所有进度输出 [env: UV_NO_PROGRESS=]</p>
<p>例如，旋转指示器或进度条。</p>
</dd>
<dt id="uv-tool-install--no-python-downloads"><a href="#uv-tool-install--no-python-downloads"><code>--no-python-downloads</code></a></dt><dd><p>禁用自动下载 Python。</p>
</dd>
<dt id="uv-tool-install--no-require-build-hashes"><a href="#uv-tool-install--no-require-build-hashes"><code>--no-require-build-hashes</code></a></dt><dd><p>不要求为每个构建依赖项提供哈希</p>
</dd>
<dt id="uv-tool-install--no-sources"><a href="#uv-tool-install--no-sources"><code>--no-sources</code></a></dt><dd><p>解析依赖项时忽略 <code>tool.uv.sources</code> 表。用于基于符合标准、可发布的包元数据进行锁定，而不是使用任何工作空间、Git、URL 或本地路径来源</p>
<p>也可以通过 <code>UV_NO_SOURCES</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--no-sources-package"><a href="#uv-tool-install--no-sources-package"><code>--no-sources-package</code></a> <i>no-sources-package</i></dt><dd><p>对指定的包不使用 <code>tool.uv.sources</code> 表中的来源 [env: <code>UV_NO_SOURCES_PACKAGE</code>=]</p>
</dd>
<dt id="uv-tool-install--offline"><a href="#uv-tool-install--offline"><code>--offline</code></a></dt><dd><p>禁用网络访问 [env: UV_OFFLINE=]</p>
<p>禁用时，uv 将仅使用本地缓存的数据和本地可用的文件。</p>
</dd>
<dt id="uv-tool-install--overrides"><a href="#uv-tool-install--overrides"><code>--overrides</code></a>, <code>--override</code> <i>overrides</i></dt><dd><p>使用给定的 requirements 文件覆盖版本 [env: <code>UV_OVERRIDE</code>=]</p>
<p>覆盖文件是类似 <code>requirements.txt</code> 的文件，强制安装某个依赖项的特定版本，而不考虑任何组成包声明的依赖项，也不考虑这是否会被视为无效的解析结果。</p>
<p>约束是<em>增量式</em>的，因为它们与组成包的依赖项合并，而覆盖是<em>绝对</em>的，因为它们会完全替换组成包的依赖项。</p>
</dd>
<dt id="uv-tool-install--prerelease"><a href="#uv-tool-install--prerelease"><code>--prerelease</code></a> <i>prerelease</i></dt><dd><p>考虑预发布版本时使用的策略。</p>
<p>默认情况下，uv 会优先选择稳定候选版本，仅在满足当前约束的每个稳定候选版本都被拒绝后才回退到预发布版本（<code>if-necessary</code>）。</p>
<p>也可以通过 <code>UV_PRERELEASE</code> 环境变量设置。</p><p>可能的值：</p>
<ul>
<li><code>disallow</code>:  禁止所有预发布版本</li>
<li><code>allow</code>:  允许所有预发布版本</li>
<li><code>if-necessary</code>:  优先选择稳定版本，必要时回退到预发布版本</li>
<li><code>explicit</code>:  对于带有显式预发布说明符的第一方包，优先选择稳定版本，必要时回退到预发布版本。对于所有其他包，禁止预发布版本</li>
<li><code>if-necessary-or-explicit</code>:  <code>if-necessary</code> 的已弃用别名</li>
</ul></dd>
<dt id="uv-tool-install--prerelease-package"><a href="#uv-tool-install--prerelease-package"><code>--prerelease-package</code></a> <i>prerelease-package</i></dt><dd><p>考虑特定包的预发布版本时使用的策略。</p>
<p>接受格式为 <code>PACKAGE=MODE</code> 的包-模式对，其中 <code>MODE</code> 是 <code>--prerelease</code> 接受的任何值。</p>
<p>可以为不同的包多次提供。</p>
</dd>
<dt id="uv-tool-install--project"><a href="#uv-tool-install--project"><code>--project</code></a> <i>project</i></dt><dd><p>在给定目录中发现项目。</p>
<p>所有 <code>pyproject.toml</code>、<code>uv.toml</code> 和 <code>.python-version</code> 文件都将通过从项目根目录向上遍历目录树来发现，项目的虚拟环境（<code>.venv</code>）也是如此。</p>
<p>其他命令行参数（例如相对路径）将相对于当前工作目录进行解析。</p>
<p>要完全更改工作目录，请参阅 <code>--directory</code>。</p>
<p>此设置在 <code>uv pip</code> 接口中使用时无效。</p>
<p>也可以通过 <code>UV_PROJECT</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--python"><a href="#uv-tool-install--python"><code>--python</code></a>, <code>-p</code> <i>python</i></dt><dd><p>用于构建工具环境的 Python 解释器。</p>
<p>有关 Python 发现和支持的请求格式的详细信息，请参阅 <a href="#uv-python">uv python</a>。</p>
<p>也可以通过 <code>UV_PYTHON</code> 环境变量设置。</p></dd>
<dt id="uv-tool-install--python-platform"><a href="#uv-tool-install--python-platform"><code>--python-platform</code></a> <i>python-platform</i></dt><dd><p>应为其安装依赖项的平台。</p>
<p>以“目标三元组”表示，这是一个从 CPU、供应商和操作系统名称方面描述目标平台的字符串，例如 <code>x86_64-unknown-linux-gnu</code> 或 <code>aarch64-apple-darwin</code>。</p>
<p>以 macOS（Darwin）为目标时，默认最低版本为 <code>13.0</code>。使用 <code>MACOSX_DEPLOYMENT_TARGET</code> 指定不同的最低版本，例如 <code>14.0</code>。</p>
<p>以 iOS 为目标时，默认最低版本为 <code>13.0</code>。使用 <code>IPHONEOS_DEPLOYMENT_TARGET</code> 指定不同的最低版本，例如 <code>14.0</code>。</p>
<p>以 Android 为目标时，默认最低 Android API 级别为 <code>24</code>。使用 <code>ANDROID_API_LEVEL</code> 指定不同的最低版本，例如 <code>26</code>。</p>
<p>警告：指定后，uv 将选择与<em>目标</em>平台兼容的 wheel；因此，安装的分发包可能与<em>当前</em>平台不兼容。相反，从源代码构建的任何分发包可能与<em>目标</em>平台不兼容，因为它们将为<em>当前</em>平台构建。<code>--python-platform</code> 选项适用于高级用例。</p>
<p>可能的值：</p>
<ul>
<li><code>windows</code>:  <code>x86_64-pc-windows-msvc</code> 的别名，Windows 的默认目标</li>
<li><code>linux</code>:  <code>x86_64-unknown-linux-gnu</code> 的别名，Linux 的默认目标</li>
<li><code>macos</code>:  <code>aarch64-apple-darwin</code> 的别名，macOS 的默认目标</li>
<li><code>x86_64-pc-windows-msvc</code>:  64 位 x86 Windows 目标</li>
<li><code>aarch64-pc-windows-msvc</code>:  ARM64 Windows 目标</li>
<li><code>i686-pc-windows-msvc</code>:  32 位 x86 Windows 目标</li>
<li><code>x86_64-unknown-linux-gnu</code>:  x86 Linux 目标。等同于 <code>x86_64-manylinux_2_28</code></li>
<li><code>aarch64-apple-darwin</code>:  基于 ARM 的 macOS 目标，如在 Apple Silicon 设备上所见</li>
<li><code>x86_64-apple-darwin</code>:  x86 macOS 目标</li>
<li><code>aarch64-unknown-linux-gnu</code>:  ARM64 Linux 目标。等同于 <code>aarch64-manylinux_2_28</code></li>
<li><code>aarch64-unknown-linux-musl</code>:  ARM64 Linux 目标</li>
<li><code>x86_64-unknown-linux-musl</code>:  <code>x86_64</code> Linux 目标</li>
<li><code>riscv64-unknown-linux</code>:  RISCV64 Linux 目标</li>
<li><code>x86_64-manylinux2014</code>:  用于 <code>manylinux2014</code> 平台的 <code>x86_64</code> 目标。等同于 <code>x86_64-manylinux_2_17</code></li>
<li><code>x86_64-manylinux_2_17</code>:  用于 <code>manylinux_2_17</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_28</code>:  用于 <code>manylinux_2_28</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_31</code>:  用于 <code>manylinux_2_31</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_32</code>:  用于 <code>manylinux_2_32</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_33</code>:  用于 <code>manylinux_2_33</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_34</code>:  用于 <code>manylinux_2_34</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_35</code>:  用于 <code>manylinux_2_35</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_36</code>:  用于 <code>manylinux_2_36</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_37</code>:  用于 <code>manylinux_2_37</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_38</code>:  用于 <code>manylinux_2_38</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_39</code>:  用于 <code>manylinux_2_39</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_40</code>:  用于 <code>manylinux_2_40</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>aarch64-manylinux2014</code>:  用于 <code>manylinux2014</code> 平台的 ARM64 目标。等同于 <code>aarch64-manylinux_2_17</code></li>
<li><code>aarch64-manylinux_2_17</code>:  用于 <code>manylinux_2_17</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_28</code>:  用于 <code>manylinux_2_28</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_31</code>:  用于 <code>manylinux_2_31</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_32</code>:  用于 <code>manylinux_2_32</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_33</code>:  用于 <code>manylinux_2_33</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_34</code>:  用于 <code>manylinux_2_34</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_35</code>:  用于 <code>manylinux_2_35</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_36</code>:  用于 <code>manylinux_2_36</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_37</code>:  用于 <code>manylinux_2_37</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_38</code>:  用于 <code>manylinux_2_38</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_39</code>:  用于 <code>manylinux_2_39</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_40</code>:  用于 <code>manylinux_2_40</code> 平台的 ARM64 目标</li>
<li><code>aarch64-linux-android</code>:  ARM64 Android 目标</li>
<li><code>x86_64-linux-android</code>:  <code>x86_64</code> Android 目标</li>
<li><code>wasm32-pyodide2024</code>:  使用 Pyodide 2024 平台的 wasm32 目标。适用于 Python 3.12。请参阅 <a href="https://pyodide.org/en/stable/development/abi/312.html">https://pyodide.org/en/stable/development/abi/312.html</a></li>
<li><code>wasm32-pyodide2025</code>:  使用 Pyodide 2025 平台的 wasm32 目标。适用于 Python 3.13。请参阅 <a href="https://pyodide.org/en/stable/development/abi/313.html">https://pyodide.org/en/stable/development/abi/313.html</a></li>
<li><code>wasm32-pyemscripten_2026_0</code>:  使用 <code>pyemscripten_2026_0</code> 平台的 wasm32 目标。适用于 Python 3.14。请参阅 <a href="https://pyodide.org/en/stable/development/abi/314.html">https://pyodide.org/en/stable/development/abi/314.html</a></li>
<li><code>arm64-apple-ios</code>:  iOS 设备的 ARM64 目标</li>
<li><code>arm64-apple-ios-simulator</code>:  iOS 模拟器的 ARM64 目标</li>
<li><code>x86_64-apple-ios-simulator</code>:  iOS 模拟器的 <code>x86_64</code> 目标</li>
</ul></dd>
<dt id="uv-tool-install--quiet"><a href="#uv-tool-install--quiet"><code>--quiet</code></a>, <code>-q</code></dt><dd><p>使用静默输出。</p>
<p>重复此选项（例如 <code>-qq</code>）将启用静默模式，在该模式下 uv 不会向 stdout 写入任何输出。</p>
</dd>
<dt id="uv-tool-install--refresh"><a href="#uv-tool-install--refresh"><code>--refresh</code></a></dt><dd><p>刷新所有缓存数据</p>
</dd>
<dt id="uv-tool-install--refresh-package"><a href="#uv-tool-install--refresh-package"><code>--refresh-package</code></a> <i>refresh-package</i></dt><dd><p>刷新特定包的缓存数据</p>
</dd>
<dt id="uv-tool-install--reinstall"><a href="#uv-tool-install--reinstall"><code>--reinstall</code></a>, <code>--force-reinstall</code></dt><dd><p>重新安装所有包，无论它们是否已经安装。隐含 <code>--refresh</code></p>
</dd>
<dt id="uv-tool-install--reinstall-package"><a href="#uv-tool-install--reinstall-package"><code>--reinstall-package</code></a> <i>reinstall-package</i></dt><dd><p>重新安装特定包，无论它是否已经安装。隐含 <code>--refresh-package</code></p>
</dd>
<dt id="uv-tool-install--require-build-hashes"><a href="#uv-tool-install--require-build-hashes"><code>--require-build-hashes</code></a></dt><dd><p>要求所有构建依赖项都提供哈希。</p>
<p>哈希可以在 <code>tool.uv.build-constraint-dependencies</code> 中提供，也可以在 <code>build-system.requires</code> 中通过 URL 片段（例如 <code>#sha256=...</code>）提供。这不要求运行时依赖项提供哈希。</p>
<p>这与 <code>--require-hashes</code> 是分开的：对于 <code>uv pip</code> 安装，该选项适用于运行时依赖项；对于 <code>uv build</code>，它适用于命令行构建约束。</p>
<p>当 uv 使用其内置的 <code>uv_build</code> 后端时，不需要哈希，因为它是 uv 可执行文件的一部分。当禁用构建隔离时，构建依赖项必须已经安装，并且不会检查它们的哈希。</p>
</dd>
<dt id="uv-tool-install--resolution"><a href="#uv-tool-install--resolution"><code>--resolution</code></a> <i>resolution</i></dt><dd><p>在为给定包需求的不同兼容版本之间进行选择时使用的策略。</p>
<p>默认情况下，uv 将使用每个包的最新兼容版本（<code>highest</code>）。</p>
<p>也可以通过 <code>UV_RESOLUTION</code> 环境变量设置。</p><p>可能的值：</p>
<ul>
<li><code>highest</code>:  解析每个包的最高兼容版本</li>
<li><code>lowest</code>:  解析每个包的最低兼容版本</li>
<li><code>lowest-direct</code>:  解析任何直接依赖项的最低兼容版本，以及任何传递依赖项的最高兼容版本</li>
</ul></dd>
<dt id="uv-tool-install--system-certs"><a href="#uv-tool-install--system-certs"><code>--system-certs</code></a></dt><dd><p>是否从平台的原生证书存储加载 TLS 证书 [env: UV_SYSTEM_CERTS=]</p>
<p>默认情况下，uv 使用捆绑的 Mozilla 根证书，这提高了可移植性和性能（尤其是在 macOS 上）。</p>
<p>但是，在某些情况下，您可能希望使用平台的原生证书存储，特别是当您依赖包含在系统证书存储中的企业信任根（例如用于强制代理）时。</p>
</dd>
<dt id="uv-tool-install--torch-backend"><a href="#uv-tool-install--torch-backend"><code>--torch-backend</code></a> <i>torch-backend</i></dt><dd><p>获取 PyTorch 生态系统中包时使用的后端（例如 <code>cpu</code>、<code>cu126</code> 或 <code>auto</code>）</p>
<p>设置后，uv 将忽略为 PyTorch 生态系统中的包配置的索引 URL，转而使用所定义的后端。</p>
<p>例如，当设置为 <code>cpu</code> 时，uv 将使用仅支持 CPU 的 PyTorch 索引；当设置为 <code>cu126</code> 时，uv 将使用适用于 CUDA 12.6 的 PyTorch 索引。</p>
<p><code>auto</code> 模式将尝试根据当前安装的 CUDA 驱动程序检测合适的 PyTorch 索引。</p>
<p>此选项处于预览阶段，可能会在任何未来版本中发生变化。</p>
<p>也可以通过 <code>UV_TORCH_BACKEND</code> 环境变量设置。</p><p>可能的值：</p>
<ul>
<li><code>auto</code>:  根据操作系统和 CUDA 驱动程序版本选择合适的 PyTorch 索引</li>
<li><code>cpu</code>:  使用仅支持 CPU 的 PyTorch 索引</li>
<li><code>cu132</code>:  使用适用于 CUDA 13.2 的 PyTorch 索引</li>
<li><code>cu130</code>:  使用适用于 CUDA 13.0 的 PyTorch 索引</li>
<li><code>cu129</code>:  使用适用于 CUDA 12.9 的 PyTorch 索引</li>
<li><code>cu128</code>:  使用适用于 CUDA 12.8 的 PyTorch 索引</li>
<li><code>cu126</code>:  使用适用于 CUDA 12.6 的 PyTorch 索引</li>
<li><code>cu125</code>:  使用适用于 CUDA 12.5 的 PyTorch 索引</li>
<li><code>cu124</code>:  使用适用于 CUDA 12.4 的 PyTorch 索引</li>
<li><code>cu123</code>:  使用适用于 CUDA 12.3 的 PyTorch 索引</li>
<li><code>cu122</code>:  使用适用于 CUDA 12.2 的 PyTorch 索引</li>
<li><code>cu121</code>:  使用适用于 CUDA 12.1 的 PyTorch 索引</li>
<li><code>cu120</code>:  使用适用于 CUDA 12.0 的 PyTorch 索引</li>
<li><code>cu118</code>:  使用适用于 CUDA 11.8 的 PyTorch 索引</li>
<li><code>cu117</code>:  使用适用于 CUDA 11.7 的 PyTorch 索引</li>
<li><code>cu116</code>:  使用适用于 CUDA 11.6 的 PyTorch 索引</li>
<li><code>cu115</code>:  使用适用于 CUDA 11.5 的 PyTorch 索引</li>
<li><code>cu114</code>:  使用适用于 CUDA 11.4 的 PyTorch 索引</li>
<li><code>cu113</code>:  使用适用于 CUDA 11.3 的 PyTorch 索引</li>
<li><code>cu112</code>:  使用适用于 CUDA 11.2 的 PyTorch 索引</li>
<li><code>cu111</code>:  使用适用于 CUDA 11.1 的 PyTorch 索引</li>
<li><code>cu110</code>:  使用适用于 CUDA 11.0 的 PyTorch 索引</li>
<li><code>cu102</code>:  使用适用于 CUDA 10.2 的 PyTorch 索引</li>
<li><code>cu101</code>:  使用适用于 CUDA 10.1 的 PyTorch 索引</li>
<li><code>cu100</code>:  使用适用于 CUDA 10.0 的 PyTorch 索引</li>
<li><code>cu92</code>:  使用适用于 CUDA 9.2 的 PyTorch 索引</li>
<li><code>cu91</code>:  使用适用于 CUDA 9.1 的 PyTorch 索引</li>
<li><code>cu90</code>:  使用适用于 CUDA 9.0 的 PyTorch 索引</li>
<li><code>cu80</code>:  使用适用于 CUDA 8.0 的 PyTorch 索引</li>
<li><code>rocm7.2</code>:  使用适用于 ROCm 7.2 的 PyTorch 索引</li>
<li><code>rocm7.1</code>:  使用适用于 ROCm 7.1 的 PyTorch 索引</li>
<li><code>rocm7.0</code>:  使用适用于 ROCm 7.0 的 PyTorch 索引</li>
<li><code>rocm6.4</code>:  使用适用于 ROCm 6.4 的 PyTorch 索引</li>
<li><code>rocm6.3</code>:  使用适用于 ROCm 6.3 的 PyTorch 索引</li>
<li><code>rocm6.2.4</code>:  使用适用于 ROCm 6.2.4 的 PyTorch 索引</li>
<li><code>rocm6.2</code>:  使用适用于 ROCm 6.2 的 PyTorch 索引</li>
<li><code>rocm6.1</code>:  使用适用于 ROCm 6.1 的 PyTorch 索引</li>
<li><code>rocm6.0</code>:  使用适用于 ROCm 6.0 的 PyTorch 索引</li>
<li><code>rocm5.7</code>:  使用适用于 ROCm 5.7 的 PyTorch 索引</li>
<li><code>rocm5.6</code>:  使用适用于 ROCm 5.6 的 PyTorch 索引</li>
<li><code>rocm5.5</code>:  使用适用于 ROCm 5.5 的 PyTorch 索引</li>
<li><code>rocm5.4.2</code>:  使用适用于 ROCm 5.4.2 的 PyTorch 索引</li>
<li><code>rocm5.4</code>:  使用适用于 ROCm 5.4 的 PyTorch 索引</li>
<li><code>rocm5.3</code>:  使用适用于 ROCm 5.3 的 PyTorch 索引</li>
<li><code>rocm5.2</code>:  使用适用于 ROCm 5.2 的 PyTorch 索引</li>
<li><code>rocm5.1.1</code>:  使用适用于 ROCm 5.1.1 的 PyTorch 索引</li>
<li><code>rocm4.2</code>:  使用适用于 ROCm 4.2 的 PyTorch 索引</li>
<li><code>rocm4.1</code>:  使用适用于 ROCm 4.1 的 PyTorch 索引</li>
<li><code>rocm4.0.1</code>:  使用适用于 ROCm 4.0.1 的 PyTorch 索引</li>
<li><code>xpu</code>:  使用适用于 Intel XPU 的 PyTorch 索引</li>
</ul></dd>
<dt id="uv-tool-install--upgrade"><a href="#uv-tool-install--upgrade"><code>--upgrade</code></a>, <code>-U</code></dt><dd><p>允许升级包，忽略任何现有输出文件中锁定的版本。隐含 <code>--refresh</code></p>
</dd>
<dt id="uv-tool-install--upgrade-group"><a href="#uv-tool-install--upgrade-group"><code>--upgrade-group</code></a> <i>upgrade-group</i></dt><dd><p>允许升级依赖项组中的所有包，忽略任何现有输出文件中锁定的版本</p>
</dd>
<dt id="uv-tool-install--upgrade-package"><a href="#uv-tool-install--upgrade-package"><code>--upgrade-package</code></a>, <code>-P</code> <i>upgrade-package</i></dt><dd><p>允许升级特定包，忽略任何现有输出文件中锁定的版本。隐含 <code>--refresh-package</code></p>
</dd>
<dt id="uv-tool-install--verbose"><a href="#uv-tool-install--verbose"><code>--verbose</code></a>, <code>-v</code></dt><dd><p>使用详细输出。</p>
<p>可以使用 <code>RUST_LOG</code> 环境变量配置细粒度日志记录。（<a href="https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives">https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives</a>）</p>
</dd>
<dt id="uv-tool-install--with"><a href="#uv-tool-install--with"><code>--with</code></a>, <code>-w</code> <i>with</i></dt><dd><p>包含以下附加依赖项</p>
</dd>
<dt id="uv-tool-install--with-editable"><a href="#uv-tool-install--with-editable"><code>--with-editable</code></a> <i>with-editable</i></dt><dd><p>以可编辑模式包含给定的包</p>
</dd>
<dt id="uv-tool-install--with-executables-from"><a href="#uv-tool-install--with-executables-from"><code>--with-executables-from</code></a> <i>with-executables-from</i></dt><dd><p>从以下包安装可执行文件</p>
</dd>
<dt id="uv-tool-install--with-requirements"><a href="#uv-tool-install--with-requirements"><code>--with-requirements</code></a> <i>with-requirements</i></dt><dd><p>使用给定文件中列出的包运行。</p>
<p>支持以下格式：<code>requirements.txt</code>、带有内联元数据的 <code>.py</code> 文件，以及 <code>pylock.toml</code>。</p>
</dd>
</dl>

### uv tool upgrade
placeholder

<h3 class="cli-reference">用法</h3>

```
uv tool upgrade [OPTIONS] <NAME>...
```

<h3 class="cli-reference">参数</h3>

<dl class="cli-reference">
<dt id="uv-tool-upgrade--name"><a href="#uv-tool-upgrade--name"><code>NAME</code></a></dt><dd>要升级的工具名称，以及可选的版本说明符</dd>
</dl>

<h3 class="cli-reference">选项</h3>

<dl class="cli-reference">
<dt id="uv-tool-upgrade--all"><a href="#uv-tool-upgrade--all"><code>--all</code></a></dt><dd><p>升级所有工具</p>
</dd>
<dt id="uv-tool-upgrade--allow-insecure-host"><a href="#uv-tool-upgrade--allow-insecure-host"><code>--allow-insecure-host</code></a>, <code>--trusted-host</code> <i>allow-insecure-host</i></dt><dd><p>允许与主机建立不安全的连接。</p>
<p>可多次提供。</p>
<p>应接受主机名（例如 <code>localhost</code>）、主机-端口对（例如 <code>localhost:8080</code>）或 URL（例如 <code>https://localhost</code>）。</p>
<p>警告：此列表中包含的主机将不会根据系统的证书存储进行验证。仅当处于网络可信的安全环境中时才使用 <code>--allow-insecure-host</code>，因为它会绕过 SSL 验证，可能使你遭受 MITM 攻击。</p>
<p>也可以使用 <code>UV_INSECURE_HOST</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--cache-dir"><a href="#uv-tool-upgrade--cache-dir"><code>--cache-dir</code></a> <i>cache-dir</i></dt><dd><p>缓存目录的路径。</p>
<p>在 macOS 和 Linux 上默认为 <code>$XDG_CACHE_HOME/uv</code> 或 <code>$HOME/.cache/uv</code>，在 Windows 上默认为 <code>%LOCALAPPDATA%\uv\cache</code>。</p>
<p>要查看缓存目录的位置，请运行 <code>uv cache dir</code>。</p>
<p>也可以使用 <code>UV_CACHE_DIR</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--color"><a href="#uv-tool-upgrade--color"><code>--color</code></a> <i>color-choice</i></dt><dd><p>控制输出中颜色的使用。</p>
<p>默认情况下，uv 在写入终端时会自动检测是否支持颜色。</p>
<p>可选值：</p>
<ul>
<li><code>auto</code>：仅在输出到支持颜色的终端或 TTY 时启用彩色输出</li>
<li><code>always</code>：无论检测到的环境如何，均启用彩色输出</li>
<li><code>never</code>：禁用彩色输出</li>
</ul></dd>
<dt id="uv-tool-upgrade--compile-bytecode"><a href="#uv-tool-upgrade--compile-bytecode"><code>--compile-bytecode</code></a>, <code>--compile</code></dt><dd><p>安装后将 Python 文件编译为字节码。</p>
<p>默认情况下，uv 不会将 Python（<code>.py</code>）文件编译为字节码（<code>__pycache__/*.pyc</code>）；而是在首次导入模块时才延迟编译。对于启动时间至关重要的用例（例如 CLI 应用和 Docker 容器），可以启用此选项，用更长的安装时间换取更快的启动时间。</p>
<p>启用后，安装操作（例如 <code>uv pip install</code>）将编译已安装或重新安装的 Python 文件。执行同步操作的命令（例如 <code>uv sync</code> 或 <code>uv run</code>）将处理整个 site-packages 目录，包括未被修改的包。</p>
<p>也可以使用 <code>UV_COMPILE_BYTECODE</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--config-file"><a href="#uv-tool-upgrade--config-file"><code>--config-file</code></a> <i>config-file</i></dt><dd><p>用于配置的 <code>uv.toml</code> 文件的路径。</p>
<p>虽然 uv 配置可以包含在 <code>pyproject.toml</code> 文件中，但在此上下文中不允许使用。</p>
<p>也可以使用 <code>UV_CONFIG_FILE</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--config-setting"><a href="#uv-tool-upgrade--config-setting"><code>--config-setting</code></a>, <code>--config-settings</code>, <code>-C</code> <i>config-setting</i></dt><dd><p>传递给 PEP 517 构建后端的设置，以 <code>KEY=VALUE</code> 对的形式指定</p>
</dd>
<dt id="uv-tool-upgrade--config-setting-package"><a href="#uv-tool-upgrade--config-setting-package"><code>--config-setting-package</code></a>, <code>--config-settings-package</code> <i>config-setting-package</i></dt><dd><p>为特定包传递给 PEP 517 构建后端的设置，以 <code>PACKAGE:KEY=VALUE</code> 对的形式指定</p>
</dd>
<dt id="uv-tool-upgrade--default-index"><a href="#uv-tool-upgrade--default-index"><code>--default-index</code></a> <i>default-index</i></dt><dd><p>默认包索引（默认为：<a href="https://pypi.org/simple">https://pypi.org/simple</a>）。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或采用相同格式布局的本地目录。</p>
<p>此标志指定的索引优先级低于通过 <code>--index</code> 标志指定的所有其他索引。</p>
<p>在 <code>uv.toml</code> 或 <code>pyproject.toml</code> 中配置的索引可以按名称选择。启用 <code>index-by-name</code> 预览功能可优先使用索引名称而不是相对路径。</p>
<p>也可以使用 <code>UV_DEFAULT_INDEX</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--directory"><a href="#uv-tool-upgrade--directory"><code>--directory</code></a> <i>directory</i></dt><dd><p>在运行命令之前切换到给定目录。</p>
<p>相对路径以给定目录为基准进行解析。</p>
<p>如果只想更改项目根目录，请参阅 <code>--project</code>。</p>
<p>也可以使用 <code>UV_WORKING_DIR</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--exclude-newer"><a href="#uv-tool-upgrade--exclude-newer"><code>--exclude-newer</code></a> <i>exclude-newer</i></dt><dd><p>将候选包限制为在给定日期之前上传的包。</p>
<p>该日期与每个分发包构件的上传时间（即每个文件上传到包索引的时间）进行比较，而不是与包版本的发布日期进行比较。</p>
<p>接受 RFC 3339 时间戳（例如 <code>2006-12-02T02:07:43Z</code>）、相同格式的本地日期（例如 <code>2006-12-02</code>，根据系统配置的时区解析）、&quot;友好&quot;时长（例如 <code>24 hours</code>、<code>1 week</code>、<code>30 days</code>），或 ISO 8601 时长（例如 <code>PT24H</code>、<code>P7D</code>、<code>P30D</code>）。</p>
<p>时长不考虑本地时区的语义，始终解析为固定的秒数，并假定一天为 24 小时（例如忽略夏令时转换）。不允许使用月和年等日历单位。</p>
<p>使用 <code>false</code> 禁用 <code>exclude-newer</code>。</p>
<p>也可以使用 <code>UV_EXCLUDE_NEWER</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--exclude-newer-package"><a href="#uv-tool-upgrade--exclude-newer-package"><code>--exclude-newer-package</code></a> <i>exclude-newer-package</i></dt><dd><p>将特定包的候选包限制为在给定日期之前上传的包。</p>
<p>接受格式为 <code>PACKAGE=DATE</code> 的包-日期对，其中 <code>DATE</code> 可以是 RFC 3339 时间戳（例如 <code>2006-12-02T02:07:43Z</code>）、相同格式的本地日期（例如 <code>2006-12-02</code>，根据系统配置的时区解析）、&quot;友好&quot;时长（例如 <code>24 hours</code>、<code>1 week</code>、<code>30 days</code>），或 ISO 8601 时长（例如 <code>PT24H</code>、<code>P7D</code>、<code>P30D</code>）。</p>
<p>时长不考虑本地时区的语义，始终解析为固定的秒数，并假定一天为 24 小时（例如忽略夏令时转换）。不允许使用月和年等日历单位。</p>
<p>可为不同包多次提供。</p>
</dd>
<dt id="uv-tool-upgrade--extra-index-url"><a href="#uv-tool-upgrade--extra-index-url"><code>--extra-index-url</code></a> <i>extra-index-url</i></dt><dd><p>（已弃用：请改用 <code>--index</code>）除 <code>--index-url</code> 之外要使用的其他包索引 URL。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或采用相同格式布局的本地目录。</p>
<p>通过此标志提供的所有索引都优先于 <code>--index-url</code> 指定的索引（默认为 PyPI）。当提供多个 <code>--extra-index-url</code> 标志时，靠前的值优先。</p>
<p>也可以使用 <code>UV_EXTRA_INDEX_URL</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--find-links"><a href="#uv-tool-upgrade--find-links"><code>--find-links</code></a>, <code>-f</code> <i>find-links</i></dt><dd><p>除在注册表索引中找到的候选分发包之外，还要搜索的位置。</p>
<p>如果是路径，则目标必须是一个目录，其顶层包含 wheel 文件（<code>.whl</code>）或源代码分发版（例如 <code>.tar.gz</code> 或 <code>.zip</code>）形式的包。</p>
<p>如果是 URL，则该页面必须包含一个扁平列表，其中链接指向符合上述格式的包文件。</p>
<p>也可以使用 <code>UV_FIND_LINKS</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--fork-strategy"><a href="#uv-tool-upgrade--fork-strategy"><code>--fork-strategy</code></a> <i>fork-strategy</i></dt><dd><p>在跨 Python 版本和平台为给定包选择多个版本时使用的策略。</p>
<p>默认情况下，uv 会针对每个受支持的 Python 版本（<code>requires-python</code>）优化选择每个包的最新版本，同时尽量减少跨平台选择的版本数量。</p>
<p>在 <code>fewest</code> 策略下，uv 会尽量减少每个包选择的版本数量，优先选择与更广泛的受支持 Python 版本或平台兼容的较旧版本。</p>
<p>也可以使用 <code>UV_FORK_STRATEGY</code> 环境变量进行设置。</p><p>可选值：</p>
<ul>
<li><code>fewest</code>：为每个包优化选择最少数量的版本。如果较旧版本与更广泛的受支持 Python 版本或平台兼容，则可能优先选择较旧版本</li>
<li><code>requires-python</code>：针对每个受支持的 Python 版本，优化选择每个包的最新受支持版本</li>
</ul></dd>
<dt id="uv-tool-upgrade--help"><a href="#uv-tool-upgrade--help"><code>--help</code></a>, <code>-h</code></dt><dd><p>显示此命令的简明帮助</p>
</dd>
<dt id="uv-tool-upgrade--index"><a href="#uv-tool-upgrade--index"><code>--index</code></a> <i>index</i></dt><dd><p>解析依赖项时要使用的索引，作为默认索引的补充。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或采用相同格式布局的本地目录。</p>
<p>通过此标志提供的所有索引都优先于 <code>--default-index</code> 指定的索引（默认为 PyPI）。当提供多个 <code>--index</code> 标志时，靠前的值优先。</p>
<p>在 <code>uv.toml</code> 或 <code>pyproject.toml</code> 中配置的索引可以按名称选择。启用 <code>index-by-name</code> 预览功能可优先使用索引名称而不是相对路径。</p>
<p>在 Unix 上可以使用 <code>./</code> 或 <code>../</code>，在 Windows 上可以使用 <code>.\\</code>、<code>..\\</code>、<code>./</code> 或 <code>../</code> 将相对路径与索引名称区分开。</p>
<p>也可以使用 <code>UV_INDEX</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--index-strategy"><a href="#uv-tool-upgrade--index-strategy"><code>--index-strategy</code></a> <i>index-strategy</i></dt><dd><p>针对多个索引 URL 进行解析时使用的策略。</p>
<p>默认情况下，uv 会在第一个提供给定包的索引处停止，并将解析限制在该第一个索引上存在的版本（<code>first-index</code>）。这可以防止&quot;依赖混淆&quot;攻击，即攻击者可以将同名恶意包上传到备用索引。</p>
<p>也可以使用 <code>UV_INDEX_STRATEGY</code> 环境变量进行设置。</p><p>可选值：</p>
<ul>
<li><code>first-index</code>：仅使用第一个返回给定包名匹配结果的索引的结果</li>
<li><code>unsafe-first-match</code>：在所有索引中搜索每个包名，耗尽第一个索引中的版本后再继续搜索下一个</li>
<li><code>unsafe-best-match</code>：在所有索引中搜索每个包名，优先选择找到的&quot;最佳&quot;版本。如果某个包版本存在于多个索引中，则只看第一个索引的条目</li>
</ul></dd>
<dt id="uv-tool-upgrade--index-url"><a href="#uv-tool-upgrade--index-url"><code>--index-url</code></a>, <code>-i</code> <i>index-url</i></dt><dd><p>（已弃用：请改用 <code>--default-index</code>）Python 包索引的 URL（默认为：<a href="https://pypi.org/simple">https://pypi.org/simple</a>）。</p>
<p>接受符合 PEP 503（简单仓库 API）的仓库，或采用相同格式布局的本地目录。</p>
<p>此标志指定的索引优先级低于通过 <code>--extra-index-url</code> 标志指定的所有其他索引。</p>
<p>也可以使用 <code>UV_INDEX_URL</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--keyring-provider"><a href="#uv-tool-upgrade--keyring-provider"><code>--keyring-provider</code></a> <i>keyring-provider</i></dt><dd><p>尝试使用 <code>keyring</code> 对索引 URL 进行身份验证。</p>
<p>目前仅支持 <code>--keyring-provider subprocess</code>，它配置 uv 使用 <code>keyring</code> CLI 来处理身份验证。</p>
<p>默认为 <code>disabled</code>。</p>
<p>也可以使用 <code>UV_KEYRING_PROVIDER</code> 环境变量进行设置。</p><p>可选值：</p>
<ul>
<li><code>disabled</code>：不使用 keyring 查找凭据</li>
<li><code>subprocess</code>：使用 <code>keyring</code> 命令查找凭据</li>
</ul></dd>
<dt id="uv-tool-upgrade--link-mode"><a href="#uv-tool-upgrade--link-mode"><code>--link-mode</code></a> <i>link-mode</i></dt><dd><p>从全局缓存安装包时使用的方法。</p>
<p>在 macOS 和 Linux 上默认为 <code>clone</code>（也称为写时复制），在 Windows 上默认为 <code>hardlink</code>。</p>
<p>警告：不建议使用 symlink 链接模式，因为它会在缓存和目标环境之间建立紧密耦合。例如，清除缓存（<code>uv cache clean</code>）会因删除底层源文件而导致所有已安装的包损坏。请谨慎使用符号链接。</p>
<p>也可以使用 <code>UV_LINK_MODE</code> 环境变量进行设置。</p><p>可选值：</p>
<ul>
<li><code>clone</code>：将包从源克隆（即写时复制）到目标位置</li>
<li><code>copy</code>：将包从源复制到目标位置</li>
<li><code>hardlink</code>：将包从源硬链接到目标位置</li>
<li><code>symlink</code>：将包从源符号链接到目标位置</li>
</ul></dd>
<dt id="uv-tool-upgrade--managed-python"><a href="#uv-tool-upgrade--managed-python"><code>--managed-python</code></a></dt><dd><p>要求使用 uv 管理的 Python 版本 [env: UV_MANAGED_PYTHON=]</p>
<p>默认情况下，uv 优先使用它管理的 Python 版本。但是，如果未安装 uv 管理的 Python，则会使用系统 Python 版本。此选项禁用系统 Python 版本。</p>
</dd>
<dt id="uv-tool-upgrade--no-binary"><a href="#uv-tool-upgrade--no-binary"><code>--no-binary</code></a></dt><dd><p>不要安装预构建的 wheel。</p>
<p>给定的包将从源代码构建并安装。解析器仍会使用预构建的 wheel（如果可用）来提取包元数据。</p>
<p>也可以使用 <code>UV_NO_BINARY</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--no-binary-package"><a href="#uv-tool-upgrade--no-binary-package"><code>--no-binary-package</code></a> <i>no-binary-package</i></dt><dd><p>不要为特定包安装预构建的 wheel [env: <code>UV_NO_BINARY_PACKAGE</code>=]</p>
</dd>
<dt id="uv-tool-upgrade--no-build"><a href="#uv-tool-upgrade--no-build"><code>--no-build</code></a></dt><dd><p>不要构建源代码分发版。</p>
<p>启用后，uv 将重用之前构建源代码分发版时缓存的 wheel，但需要构建源代码分发版的操作将退出并报错。第一方包（例如工作空间中的项目）仍会被构建。uv 也仍会构建可编辑需求，其构建后端可能会运行任意 Python 代码。</p>
<p>也可以使用 <code>UV_NO_BUILD</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--no-build-isolation"><a href="#uv-tool-upgrade--no-build-isolation"><code>--no-build-isolation</code></a></dt><dd><p>构建源代码分发版时禁用隔离。</p>
<p>假定 PEP 518 指定的构建依赖项已经安装。</p>
<p>也可以使用 <code>UV_NO_BUILD_ISOLATION</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--no-build-isolation-package"><a href="#uv-tool-upgrade--no-build-isolation-package"><code>--no-build-isolation-package</code></a> <i>no-build-isolation-package</i></dt><dd><p>为特定包构建源代码分发版时禁用隔离。</p>
<p>假定这些包由 PEP 518 指定的构建依赖项已经安装。</p>
</dd>
<dt id="uv-tool-upgrade--no-build-package"><a href="#uv-tool-upgrade--no-build-package"><code>--no-build-package</code></a> <i>no-build-package</i></dt><dd><p>不要为特定包构建源代码分发版 [env: <code>UV_NO_BUILD_PACKAGE</code>=]</p>
<p>第一方包（例如工作空间中的项目）仍会被构建。</p>
</dd>
<dt id="uv-tool-upgrade--no-cache"><a href="#uv-tool-upgrade--no-cache"><code>--no-cache</code></a>, <code>--no-cache-dir</code>, <code>-n</code></dt><dd><p>避免读写缓存，而是在操作期间使用临时目录</p>
<p>也可以使用 <code>UV_NO_CACHE</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--no-config"><a href="#uv-tool-upgrade--no-config"><code>--no-config</code></a></dt><dd><p>避免发现配置文件（<code>pyproject.toml</code>、<code>uv.toml</code>）。</p>
<p>通常，配置文件会在当前目录、父目录或用户配置目录中发现。</p>
<p>也可以使用 <code>UV_NO_CONFIG</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--no-index"><a href="#uv-tool-upgrade--no-index"><code>--no-index</code></a></dt><dd><p>忽略注册表索引（例如 PyPI），转而依赖直接 URL 依赖项以及通过 <code>--find-links</code> 提供的依赖项</p>
</dd>
<dt id="uv-tool-upgrade--no-managed-python"><a href="#uv-tool-upgrade--no-managed-python"><code>--no-managed-python</code></a></dt><dd><p>禁用 uv 管理的 Python 版本 [env: UV_NO_MANAGED_PYTHON=]</p>
<p>相反，uv 将在系统上搜索合适的 Python 版本。</p>
</dd>
<dt id="uv-tool-upgrade--no-progress"><a href="#uv-tool-upgrade--no-progress"><code>--no-progress</code></a></dt><dd><p>隐藏所有进度输出 [env: UV_NO_PROGRESS=]</p>
<p>例如旋转指示器或进度条。</p>
</dd>
<dt id="uv-tool-upgrade--no-python-downloads"><a href="#uv-tool-upgrade--no-python-downloads"><code>--no-python-downloads</code></a></dt><dd><p>禁用自动下载 Python。</p>
</dd>
<dt id="uv-tool-upgrade--no-require-build-hashes"><a href="#uv-tool-upgrade--no-require-build-hashes"><code>--no-require-build-hashes</code></a></dt><dd><p>不要求为每个构建依赖项提供哈希</p>
</dd>
<dt id="uv-tool-upgrade--no-sources"><a href="#uv-tool-upgrade--no-sources"><code>--no-sources</code></a></dt><dd><p>解析依赖项时忽略 <code>tool.uv.sources</code> 表。用于依据符合标准、可发布的包元数据进行锁定，而不是使用任何工作空间、Git、URL 或本地路径源</p>
<p>也可以使用 <code>UV_NO_SOURCES</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--no-sources-package"><a href="#uv-tool-upgrade--no-sources-package"><code>--no-sources-package</code></a> <i>no-sources-package</i></dt><dd><p>不要为指定的包使用 <code>tool.uv.sources</code> 表中的源 [env: <code>UV_NO_SOURCES_PACKAGE</code>=]</p>
</dd>
<dt id="uv-tool-upgrade--offline"><a href="#uv-tool-upgrade--offline"><code>--offline</code></a></dt><dd><p>禁用网络访问 [env: UV_OFFLINE=]</p>
<p>禁用后，uv 将仅使用本地缓存的数据和本地可用的文件。</p>
</dd>
<dt id="uv-tool-upgrade--prerelease"><a href="#uv-tool-upgrade--prerelease"><code>--prerelease</code></a> <i>prerelease</i></dt><dd><p>考虑预发布版本时使用的策略。</p>
<p>默认情况下，uv 会优先选择稳定候选版本，只有在所有满足当前约束的稳定候选版本都被拒绝后，才会回退到预发布版本（<code>if-necessary</code>）。</p>
<p>也可以使用 <code>UV_PRERELEASE</code> 环境变量进行设置。</p><p>可选值：</p>
<ul>
<li><code>disallow</code>：不允许任何预发布版本</li>
<li><code>allow</code>：允许所有预发布版本</li>
<li><code>if-necessary</code>：优先选择稳定版本，必要时回退到预发布版本</li>
<li><code>explicit</code>：对于带有显式预发布说明符的第一方包，优先选择稳定版本，必要时回退到预发布版本。对所有其他包不允许预发布版本</li>
<li><code>if-necessary-or-explicit</code>：<code>if-necessary</code> 的已弃用别名</li>
</ul></dd>
<dt id="uv-tool-upgrade--prerelease-package"><a href="#uv-tool-upgrade--prerelease-package"><code>--prerelease-package</code></a> <i>prerelease-package</i></dt><dd><p>为特定包考虑预发布版本时使用的策略。</p>
<p>接受格式为 <code>PACKAGE=MODE</code> 的包-模式对，其中 <code>MODE</code> 是 <code>--prerelease</code> 接受的任意值。</p>
<p>可为不同包多次提供。</p>
</dd>
<dt id="uv-tool-upgrade--project"><a href="#uv-tool-upgrade--project"><code>--project</code></a> <i>project</i></dt><dd><p>在给定目录中发现项目。</p>
<p>所有 <code>pyproject.toml</code>、<code>uv.toml</code> 和 <code>.python-version</code> 文件都将从项目根目录向上遍历目录树来发现，项目的虚拟环境（<code>.venv</code>）也是如此。</p>
<p>其他命令行参数（例如相对路径）将相对于当前工作目录解析。</p>
<p>如果要完全更改工作目录，请参阅 <code>--directory</code>。</p>
<p>在 <code>uv pip</code> 接口中使用时，此设置无效。</p>
<p>也可以使用 <code>UV_PROJECT</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--python"><a href="#uv-tool-upgrade--python"><code>--python</code></a>, <code>-p</code> <i>python</i></dt><dd><p>升级一个工具，并指定其使用给定的 Python 解释器来构建环境。
与 <code>--all</code> 一起使用可应用于所有工具。</p>
<p>有关 Python 发现和支持的请求格式的详细信息，请参阅 <a href="#uv-python">uv python</a>。</p>
<p>也可以使用 <code>UV_PYTHON</code> 环境变量进行设置。</p></dd>
<dt id="uv-tool-upgrade--python-platform"><a href="#uv-tool-upgrade--python-platform"><code>--python-platform</code></a> <i>python-platform</i></dt><dd><p>应安装需求的目标平台。</p>
<p>以&quot;目标三元组&quot;表示，即一个描述目标平台 CPU、供应商和操作系统名称的字符串，例如 <code>x86_64-unknown-linux-gnu</code> 或 <code>aarch64-apple-darwin</code>。</p>
<p>以 macOS（Darwin）为目标时，默认最低版本为 <code>13.0</code>。使用 <code>MACOSX_DEPLOYMENT_TARGET</code> 指定不同的最低版本，例如 <code>14.0</code>。</p>
<p>以 iOS 为目标时，默认最低版本为 <code>13.0</code>。使用 <code>IPHONEOS_DEPLOYMENT_TARGET</code> 指定不同的最低版本，例如 <code>14.0</code>。</p>
<p>以 Android 为目标时，默认最低 Android API 级别为 <code>24</code>。使用 <code>ANDROID_API_LEVEL</code> 指定不同的最低版本，例如 <code>26</code>。</p>
<p>警告：指定后，uv 将选择与<em>目标</em>平台兼容的 wheel；因此，已安装的分发包可能与<em>当前</em>平台不兼容。反之，任何从源代码构建的分发包可能与<em>目标</em>平台不兼容，因为它们将针对<em>当前</em>平台构建。<code>--python-platform</code> 选项适用于高级用例。</p>
<p>可选值：</p>
<ul>
<li><code>windows</code>：<code>x86_64-pc-windows-msvc</code> 的别名，Windows 的默认目标</li>
<li><code>linux</code>：<code>x86_64-unknown-linux-gnu</code> 的别名，Linux 的默认目标</li>
<li><code>macos</code>：<code>aarch64-apple-darwin</code> 的别名，macOS 的默认目标</li>
<li><code>x86_64-pc-windows-msvc</code>：64 位 x86 Windows 目标</li>
<li><code>aarch64-pc-windows-msvc</code>：ARM64 Windows 目标</li>
<li><code>i686-pc-windows-msvc</code>：32 位 x86 Windows 目标</li>
<li><code>x86_64-unknown-linux-gnu</code>：x86 Linux 目标。等同于 <code>x86_64-manylinux_2_28</code></li>
<li><code>aarch64-apple-darwin</code>：基于 ARM 的 macOS 目标，如 Apple Silicon 设备上所见</li>
<li><code>x86_64-apple-darwin</code>：x86 macOS 目标</li>
<li><code>aarch64-unknown-linux-gnu</code>：ARM64 Linux 目标。等同于 <code>aarch64-manylinux_2_28</code></li>
<li><code>aarch64-unknown-linux-musl</code>：ARM64 Linux 目标</li>
<li><code>x86_64-unknown-linux-musl</code>：<code>x86_64</code> Linux 目标</li>
<li><code>riscv64-unknown-linux</code>：RISCV64 Linux 目标</li>
<li><code>x86_64-manylinux2014</code>：适用于 <code>manylinux2014</code> 平台的 <code>x86_64</code> 目标。等同于 <code>x86_64-manylinux_2_17</code></li>
<li><code>x86_64-manylinux_2_17</code>：适用于 <code>manylinux_2_17</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_28</code>：适用于 <code>manylinux_2_28</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_31</code>：适用于 <code>manylinux_2_31</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_32</code>：适用于 <code>manylinux_2_32</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_33</code>：适用于 <code>manylinux_2_33</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_34</code>：适用于 <code>manylinux_2_34</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_35</code>：适用于 <code>manylinux_2_35</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_36</code>：适用于 <code>manylinux_2_36</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_37</code>：适用于 <code>manylinux_2_37</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_38</code>：适用于 <code>manylinux_2_38</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_39</code>：适用于 <code>manylinux_2_39</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>x86_64-manylinux_2_40</code>：适用于 <code>manylinux_2_40</code> 平台的 <code>x86_64</code> 目标</li>
<li><code>aarch64-manylinux2014</code>：适用于 <code>manylinux2014</code> 平台的 ARM64 目标。等同于 <code>aarch64-manylinux_2_17</code></li>
<li><code>aarch64-manylinux_2_17</code>：适用于 <code>manylinux_2_17</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_28</code>：适用于 <code>manylinux_2_28</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_31</code>：适用于 <code>manylinux_2_31</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_32</code>：适用于 <code>manylinux_2_32</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_33</code>：适用于 <code>manylinux_2_33</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_34</code>：适用于 <code>manylinux_2_34</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_35</code>：适用于 <code>manylinux_2_35</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_36</code>：适用于 <code>manylinux_2_36</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_37</code>：适用于 <code>manylinux_2_37</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_38</code>：适用于 <code>manylinux_2_38</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_39</code>：适用于 <code>manylinux_2_39</code> 平台的 ARM64 目标</li>
<li><code>aarch64-manylinux_2_40</code>：适用于 <code>manylinux_2_40</code> 平台的 ARM64 目标</li>
<li><code>aarch64-linux-android</code>：ARM64 Android 目标</li>
<li><code>x86_64-linux-android</code>：<code>x86_64</code> Android 目标</li>
<li><code>wasm32-pyodide2024</code>：使用 Pyodide 2024 平台的 wasm32 目标。适用于 Python 3.12。请参阅 <a href="https://pyodide.org/en/stable/development/abi/312.html">https://pyodide.org/en/stable/development/abi/312.html</a></li>
<li><code>wasm32-pyodide2025</code>：使用 Pyodide 2025 平台的 wasm32 目标。适用于 Python 3.13。请参阅 <a href="https://pyodide.org/en/stable/development/abi/313.html">https://pyodide.org/en/stable/development/abi/313.html</a></li>
<li><code>wasm32-pyemscripten_2026_0</code>：使用 <code>pyemscripten_2026_0</code> 平台的 wasm32 目标。适用于 Python 3.14。请参阅 <a href="https://pyodide.org/en/stable/development/abi/314.html">https://pyodide.org/en/stable/development/abi/314.html</a></li>
<li><code>arm64-apple-ios</code>：用于 iOS 设备的 ARM64 目标</li>
<li><code>arm64-apple-ios-simulator</code>：用于 iOS 模拟器的 ARM64 目标</li>
<li><code>x86_64-apple-ios-simulator</code>：用于 iOS 模拟器的 <code>x86_64</code> 目标</li>
</ul></dd>
<dt id="uv-tool-upgrade--quiet"><a href="#uv-tool-upgrade--quiet"><code>--quiet</code></a>, <code>-q</code></dt><dd><p>使用静默输出。</p>
<p>重复使用此选项（例如 <code>-qq</code>）将启用静默模式，uv 将不会向 stdout 写入任何输出。</p>
</dd>
<dt id="uv-tool-upgrade--reinstall"><a href="#uv-tool-upgrade--reinstall"><code>--reinstall</code></a>, <code>--force-reinstall</code></dt><dd><p>重新安装所有包，无论它们是否已安装。隐含 <code>--refresh</code></p>
</dd>
<dt id="uv-tool-upgrade--reinstall-package"><a href="#uv-tool-upgrade--reinstall-package"><code>--reinstall-package</code></a> <i>reinstall-package</i></dt><dd><p>重新安装特定包，无论它是否已安装。隐含 <code>--refresh-package</code></p>
</dd>
<dt id="uv-tool-upgrade--require-build-hashes"><a href="#uv-tool-upgrade--require-build-hashes"><code>--require-build-hashes</code></a></dt><dd><p>要求为所有构建依赖项提供哈希。</p>
<p>哈希可以在 <code>tool.uv.build-constraint-dependencies</code> 中提供，也可以在 <code>build-system.requires</code> 中以 URL 片段（例如 <code>#sha256=...</code>）的形式提供。这不要求为运行时依赖项提供哈希。</p>
<p>这与 <code>--require-hashes</code> 是分开的：对于 <code>uv pip</code> 安装，该选项适用于运行时需求；对于 <code>uv build</code>，它适用于命令行构建约束。</p>
<p>当 uv 使用其捆绑的 <code>uv_build</code> 后端时不需要哈希，因为它是 uv 可执行文件的一部分。禁用构建隔离时，构建依赖项必须已经安装，并且不会检查它们的哈希。</p>
</dd>
<dt id="uv-tool-upgrade--resolution"><a href="#uv-tool-upgrade--resolution"><code>--resolution</code></a> <i>resolution</i></dt><dd><p>为给定的包需求在多个兼容版本之间进行选择时使用的策略。</p>
<p>默认情况下，uv 会使用每个包的最新兼容版本（<code>highest</code>）。</p>
<p>也可以使用 <code>UV_RESOLUTION</code> 环境变量进行设置。</p><p>可选值：</p>
<ul>
<li><code>highest</code>：解析每个包的最高兼容版本</li>
<li><code>lowest</code>：解析每个包的最低兼容版本</li>
<li><code>lowest-direct</code>：解析所有直接依赖项的最低兼容版本，以及所有传递依赖项的最高兼容版本</li>
</ul></dd>
<dt id="uv-tool-upgrade--system-certs"><a href="#uv-tool-upgrade--system-certs"><code>--system-certs</code></a></dt><dd><p>是否从平台的原生证书存储加载 TLS 证书 [env: UV_SYSTEM_CERTS=]</p>
<p>默认情况下，uv 使用捆绑的 Mozilla 根证书，这提高了可移植性和性能（尤其是在 macOS 上）。</p>
<p>但是，在某些情况下，你可能希望使用平台的原生证书存储，特别是当你依赖系统证书存储中包含的企业信任根（例如用于强制代理）时。</p>
</dd>
<dt id="uv-tool-upgrade--verbose"><a href="#uv-tool-upgrade--verbose"><code>--verbose</code></a>, <code>-v</code></dt><dd><p>使用详细输出。</p>
<p>你可以使用 <code>RUST_LOG</code> 环境变量配置细粒度日志记录。（<a href="https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives">https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives</a>）</p>
</dd>
</dl>

### uv tool list
列出已安装的工具

<h3 class="cli-reference">用法</h3>

```
uv tool list [OPTIONS]
```

<h3 class="cli-reference">选项</h3>

<dl class="cli-reference">
<dt id="uv-tool-list--allow-insecure-host"><a href="#uv-tool-list--allow-insecure-host"><code>--allow-insecure-host</code></a>, <code>--trusted-host</code> <i>allow-insecure-host</i></dt><dd><p>允许与主机建立不安全连接。</p>
<p>可多次提供。</p>
<p>期望接收主机名（例如 <code>localhost</code>）、主机-端口对（例如 <code>localhost:8080</code>）或 URL（例如 <code>https://localhost</code>）。</p>
<p>警告：此列表中包含的主机不会根据系统的证书存储进行验证。请仅在具有可信来源的安全网络中使用 <code>--allow-insecure-host</code>，因为它会绕过 SSL 验证，可能使你暴露于 MITM 攻击。</p>
<p>也可以通过 <code>UV_INSECURE_HOST</code> 环境变量设置。</p></dd>
<dt id="uv-tool-list--cache-dir"><a href="#uv-tool-list--cache-dir"><code>--cache-dir</code></a> <i>cache-dir</i></dt><dd><p>缓存目录的路径。</p>
<p>在 macOS 和 Linux 上默认为 <code>$XDG_CACHE_HOME/uv</code> 或 <code>$HOME/.cache/uv</code>，在 Windows 上默认为 <code>%LOCALAPPDATA%\uv\cache</code>。</p>
<p>要查看缓存目录的位置，请运行 <code>uv cache dir</code>。</p>
<p>也可以通过 <code>UV_CACHE_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-list--color"><a href="#uv-tool-list--color"><code>--color</code></a> <i>color-choice</i></dt><dd><p>控制输出中颜色的使用。</p>
<p>默认情况下，uv 在写入终端时会自动检测颜色支持情况。</p>
<p>可能的值：</p>
<ul>
<li><code>auto</code>：仅当输出指向支持颜色的终端或 TTY 时启用彩色输出</li>
<li><code>always</code>：无论检测到的环境如何都启用彩色输出</li>
<li><code>never</code>：禁用彩色输出</li>
</ul></dd>
<dt id="uv-tool-list--config-file"><a href="#uv-tool-list--config-file"><code>--config-file</code></a> <i>config-file</i></dt><dd><p>用于配置的 <code>uv.toml</code> 文件路径。</p>
<p>虽然 uv 配置可以包含在 <code>pyproject.toml</code> 文件中，但在此上下文中不允许。</p>
<p>也可以通过 <code>UV_CONFIG_FILE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-list--directory"><a href="#uv-tool-list--directory"><code>--directory</code></a> <i>directory</i></dt><dd><p>在运行命令之前切换到给定目录。</p>
<p>相对路径以给定目录为基准解析。</p>
<p>参见 <code>--project</code> 以仅更改项目根目录。</p>
<p>也可以通过 <code>UV_WORKING_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-list--exclude-newer"><a href="#uv-tool-list--exclude-newer"><code>--exclude-newer</code></a> <i>exclude-newer</i></dt><dd><p>将候选包限制为在给定日期之前上传的包。</p>
<p>该日期与每个单独的分发产物（即每个文件上传到包索引的时间）的上传时间进行比较，而不是与包版本的发布日期进行比较。</p>
<p>接受 RFC 3339 时间戳（例如 <code>2006-12-02T02:07:43Z</code>）、相同格式的本地日期（例如 <code>2006-12-02</code>，根据系统配置的时区解析）、“友好”的时长（例如 <code>24 hours</code>、<code>1 week</code>、<code>30 days</code>）或 ISO 8601 时长（例如 <code>PT24H</code>、<code>P7D</code>、<code>P30D</code>）。</p>
<p>时长不考虑本地时区的语义，而是假定一天为 24 小时并始终解析为固定的秒数（例如忽略夏令时转换）。不允许使用月和年等日历单位。</p>
<p>使用 <code>false</code> 禁用 <code>exclude-newer</code>。</p>
<p>也可以通过 <code>UV_EXCLUDE_NEWER</code> 环境变量设置。</p></dd>
<dt id="uv-tool-list--exclude-newer-package"><a href="#uv-tool-list--exclude-newer-package"><code>--exclude-newer-package</code></a> <i>exclude-newer-package</i></dt><dd><p>将特定包的候选包限制为在给定日期之前上传的包。</p>
<p>接受格式为 <code>PACKAGE=DATE</code> 的包-日期对，其中 <code>DATE</code> 是 RFC 3339 时间戳（例如 <code>2006-12-02T02:07:43Z</code>）、相同格式的本地日期（例如 <code>2006-12-02</code>，根据系统配置的时区解析）、“友好”的时长（例如 <code>24 hours</code>、<code>1 week</code>、<code>30 days</code>）或 ISO 8601 时长（例如 <code>PT24H</code>、<code>P7D</code>、<code>P30D</code>）。</p>
<p>时长不考虑本地时区的语义，而是假定一天为 24 小时并始终解析为固定的秒数（例如忽略夏令时转换）。不允许使用月和年等日历单位。</p>
<p>可为不同的包多次提供。</p>
</dd>
<dt id="uv-tool-list--help"><a href="#uv-tool-list--help"><code>--help</code></a>, <code>-h</code></dt><dd><p>显示此命令的简明帮助</p>
</dd>
<dt id="uv-tool-list--managed-python"><a href="#uv-tool-list--managed-python"><code>--managed-python</code></a></dt><dd><p>要求使用 uv 管理的 Python 版本 [env: UV_MANAGED_PYTHON=]</p>
<p>默认情况下，uv 优先使用其管理的 Python 版本。但是，如果未安装 uv 管理的 Python，它将使用系统 Python 版本。此选项禁止使用系统 Python 版本。</p>
</dd>
<dt id="uv-tool-list--no-cache"><a href="#uv-tool-list--no-cache"><code>--no-cache</code></a>, <code>--no-cache-dir</code>, <code>-n</code></dt><dd><p>避免从缓存读取或向缓存写入，而是在操作期间使用临时目录</p>
<p>也可以通过 <code>UV_NO_CACHE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-list--no-config"><a href="#uv-tool-list--no-config"><code>--no-config</code></a></dt><dd><p>避免发现配置文件（<code>pyproject.toml</code>、<code>uv.toml</code>）。</p>
<p>通常，配置文件会在当前目录、父目录或用户配置目录中被发现。</p>
<p>也可以通过 <code>UV_NO_CONFIG</code> 环境变量设置。</p></dd>
<dt id="uv-tool-list--no-managed-python"><a href="#uv-tool-list--no-managed-python"><code>--no-managed-python</code></a></dt><dd><p>禁用 uv 管理的 Python 版本 [env: UV_NO_MANAGED_PYTHON=]</p>
<p>相反，uv 将在系统上搜索合适的 Python 版本。</p>
</dd>
<dt id="uv-tool-list--no-progress"><a href="#uv-tool-list--no-progress"><code>--no-progress</code></a></dt><dd><p>隐藏所有进度输出 [env: UV_NO_PROGRESS=]</p>
<p>例如，旋转指示器或进度条。</p>
</dd>
<dt id="uv-tool-list--offline"><a href="#uv-tool-list--offline"><code>--offline</code></a></dt><dd><p>禁用网络访问 [env: UV_OFFLINE=]</p>
<p>禁用时，uv 将仅使用本地缓存的数据和本地可用的文件。</p>
</dd>
<dt id="uv-tool-list--outdated"><a href="#uv-tool-list--outdated"><code>--outdated</code></a></dt><dd><p>列出过时的工具。</p>
<p>每个工具的最新版本将与已安装版本一起显示。已是最新版本的工具将从输出中省略。</p>
</dd>
<dt id="uv-tool-list--project"><a href="#uv-tool-list--project"><code>--project</code></a> <i>project</i></dt><dd><p>在给定目录中发现项目。</p>
<p>从项目根目录向上遍历目录树时，将发现所有 <code>pyproject.toml</code>、<code>uv.toml</code> 和 <code>.python-version</code> 文件，以及项目的虚拟环境（<code>.venv</code>）。</p>
<p>其他命令行参数（如相对路径）将相对于当前工作目录解析。</p>
<p>参见 <code>--directory</code> 以完全更改工作目录。</p>
<p>在 <code>uv pip</code> 接口中使用时，此设置无效。</p>
<p>也可以通过 <code>UV_PROJECT</code> 环境变量设置。</p></dd>
<dt id="uv-tool-list--quiet"><a href="#uv-tool-list--quiet"><code>--quiet</code></a>, <code>-q</code></dt><dd><p>使用静默输出。</p>
<p>重复此选项（例如 <code>-qq</code>）将启用静默模式，在该模式下 uv 不会向 stdout 写入任何输出。</p>
</dd>
<dt id="uv-tool-list--show-extras"><a href="#uv-tool-list--show-extras"><code>--show-extras</code></a></dt><dd><p>是否显示随每个工具安装的额外依赖项</p>
</dd>
<dt id="uv-tool-list--show-paths"><a href="#uv-tool-list--show-paths"><code>--show-paths</code></a></dt><dd><p>是否显示每个工具环境及已安装可执行文件的路径</p>
</dd>
<dt id="uv-tool-list--show-python"><a href="#uv-tool-list--show-python"><code>--show-python</code></a></dt><dd><p>是否显示与每个工具关联的 Python 版本</p>
</dd>
<dt id="uv-tool-list--show-version-specifiers"><a href="#uv-tool-list--show-version-specifiers"><code>--show-version-specifiers</code></a></dt><dd><p>是否显示用于安装每个工具的版本说明符</p>
</dd>
<dt id="uv-tool-list--show-with"><a href="#uv-tool-list--show-with"><code>--show-with</code></a></dt><dd><p>是否显示随每个工具安装的附加依赖项</p>
</dd>
<dt id="uv-tool-list--system-certs"><a href="#uv-tool-list--system-certs"><code>--system-certs</code></a></dt><dd><p>是否从平台的原生证书存储加载 TLS 证书 [env: UV_SYSTEM_CERTS=]</p>
<p>默认情况下，uv 使用内置的 Mozilla 根证书，这提高了可移植性和性能（尤其是在 macOS 上）。</p>
<p>但是，在某些情况下，你可能希望使用平台的原生证书存储，尤其是当你依赖包含在系统证书存储中的企业信任根（例如用于强制代理）时。</p>
</dd>
<dt id="uv-tool-list--verbose"><a href="#uv-tool-list--verbose"><code>--verbose</code></a>, <code>-v</code></dt><dd><p>使用详细输出。</p>
<p>你可以使用 <code>RUST_LOG</code> 环境变量配置细粒度日志记录。（<a href="https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives">https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives</a>）</p>
</dd>
</dl>

### uv tool audit
审计已安装的工具及其依赖项。

审计需要网络访问，无法在离线模式下执行。

<h3 class="cli-reference">用法</h3>

```
uv tool audit [OPTIONS] <NAME>...
```

<h3 class="cli-reference">参数</h3>

<dl class="cli-reference">
<dt id="uv-tool-audit--name"><a href="#uv-tool-audit--name"><code>NAME</code></a></dt><dd><p>要审计的已安装工具的名称</p>
</dd>
</dl>

<h3 class="cli-reference">选项</h3>

<dl class="cli-reference">
<dt id="uv-tool-audit--all"><a href="#uv-tool-audit--all"><code>--all</code></a></dt><dd><p>审计所有已安装的工具</p>
</dd>
<dt id="uv-tool-audit--allow-insecure-host"><a href="#uv-tool-audit--allow-insecure-host"><code>--allow-insecure-host</code></a>, <code>--trusted-host</code> <i>allow-insecure-host</i></dt><dd><p>允许与主机建立不安全的连接。</p>
<p>可多次提供。</p>
<p>期望接收主机名（例如 <code>localhost</code>）、主机-端口对（例如 <code>localhost:8080</code>）或 URL（例如 <code>https://localhost</code>）。</p>
<p>警告：此列表中包含的主机不会根据系统的证书存储进行验证。仅应在具有已验证来源的安全网络中使用 <code>--allow-insecure-host</code>，因为它会绕过 SSL 验证，可能使你遭受中间人攻击。</p>
<p>也可以通过 <code>UV_INSECURE_HOST</code> 环境变量设置。</p></dd>
<dt id="uv-tool-audit--cache-dir"><a href="#uv-tool-audit--cache-dir"><code>--cache-dir</code></a> <i>cache-dir</i></dt><dd><p>缓存目录的路径。</p>
<p>在 macOS 和 Linux 上默认为 <code>$XDG_CACHE_HOME/uv</code> 或 <code>$HOME/.cache/uv</code>，在 Windows 上为 <code>%LOCALAPPDATA%\uv\cache</code>。</p>
<p>要查看缓存目录的位置，请运行 <code>uv cache dir</code>。</p>
<p>也可以通过 <code>UV_CACHE_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-audit--color"><a href="#uv-tool-audit--color"><code>--color</code></a> <i>color-choice</i></dt><dd><p>控制输出中颜色的使用。</p>
<p>默认情况下，uv 在写入终端时会自动检测是否支持颜色。</p>
<p>可能的值：</p>
<ul>
<li><code>auto</code>：仅在输出发送到支持颜色的终端或 TTY 时启用彩色输出</li>
<li><code>always</code>：无论检测到的环境如何，都启用彩色输出</li>
<li><code>never</code>：禁用彩色输出</li>
</ul></dd>
<dt id="uv-tool-audit--config-file"><a href="#uv-tool-audit--config-file"><code>--config-file</code></a> <i>config-file</i></dt><dd><p>用于配置的 <code>uv.toml</code> 文件的路径。</p>
<p>虽然 uv 配置可以包含在 <code>pyproject.toml</code> 文件中，但在此上下文中不允许。</p>
<p>也可以通过 <code>UV_CONFIG_FILE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-audit--directory"><a href="#uv-tool-audit--directory"><code>--directory</code></a> <i>directory</i></dt><dd><p>在运行命令之前切换到给定目录。</p>
<p>相对路径以给定目录为基准进行解析。</p>
<p>如果只想更改项目根目录，请参见 <code>--project</code>。</p>
<p>也可以通过 <code>UV_WORKING_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-audit--help"><a href="#uv-tool-audit--help"><code>--help</code></a>, <code>-h</code></dt><dd><p>显示此命令的简明帮助</p>
</dd>
<dt id="uv-tool-audit--ignore"><a href="#uv-tool-audit--ignore"><code>--ignore</code></a> <i>ignore</i></dt><dd><p>按 ID 忽略漏洞。</p>
<p>与所提供的任何 ID（包括别名）匹配的漏洞将从审计结果中排除。</p>
<p>可多次提供。</p>
</dd>
<dt id="uv-tool-audit--ignore-until-fixed"><a href="#uv-tool-audit--ignore-until-fixed"><code>--ignore-until-fixed</code></a> <i>ignore-until-fixed</i></dt><dd><p>按 ID 忽略漏洞，但仅在无可用修复时生效。</p>
<p>与所提供的任何 ID（包括别名）匹配的漏洞，只要没有已知的修复版本，就会从审计结果中排除。一旦有修复版本可用，该漏洞将再次被报告。</p>
<p>可多次提供。</p>
</dd>
<dt id="uv-tool-audit--managed-python"><a href="#uv-tool-audit--managed-python"><code>--managed-python</code></a></dt><dd><p>要求使用 uv 管理的 Python 版本 [环境变量：UV_MANAGED_PYTHON=]</p>
<p>默认情况下，uv 优先使用由其管理的 Python 版本。但是，如果未安装 uv 管理的 Python，则会使用系统 Python 版本。此选项禁止使用系统 Python 版本。</p>
</dd>
<dt id="uv-tool-audit--no-cache"><a href="#uv-tool-audit--no-cache"><code>--no-cache</code></a>, <code>--no-cache-dir</code>, <code>-n</code></dt><dd><p>避免读取或写入缓存，而是在操作期间使用临时目录</p>
<p>也可以通过 <code>UV_NO_CACHE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-audit--no-config"><a href="#uv-tool-audit--no-config"><code>--no-config</code></a></dt><dd><p>避免发现配置文件（<code>pyproject.toml</code>、<code>uv.toml</code>）。</p>
<p>通常，配置文件会在当前目录、父目录或用户配置目录中被发现。</p>
<p>也可以通过 <code>UV_NO_CONFIG</code> 环境变量设置。</p></dd>
<dt id="uv-tool-audit--no-managed-python"><a href="#uv-tool-audit--no-managed-python"><code>--no-managed-python</code></a></dt><dd><p>禁用 uv 管理的 Python 版本 [环境变量：UV_NO_MANAGED_PYTHON=]</p>
<p>相反，uv 将在系统上搜索合适的 Python 版本。</p>
</dd>
<dt id="uv-tool-audit--no-progress"><a href="#uv-tool-audit--no-progress"><code>--no-progress</code></a></dt><dd><p>隐藏所有进度输出 [环境变量：UV_NO_PROGRESS=]</p>
<p>例如，旋转指示器或进度条。</p>
</dd>
<dt id="uv-tool-audit--no-python-downloads"><a href="#uv-tool-audit--no-python-downloads"><code>--no-python-downloads</code></a></dt><dd><p>禁用 Python 的自动下载。</p>
</dd>
<dt id="uv-tool-audit--output-format"><a href="#uv-tool-audit--output-format"><code>--output-format</code></a> <i>output-format</i></dt><dd><p>选择输出格式</p>
<p>[默认值：text]</p><p>可能的值：</p>
<ul>
<li><code>text</code>：以人类可读的格式显示结果</li>
<li><code>json</code>：以 JSON 格式显示结果</li>
<li><code>sarif</code>：以 SARIF 格式显示结果</li>
</ul></dd>
<dt id="uv-tool-audit--project"><a href="#uv-tool-audit--project"><code>--project</code></a> <i>project</i></dt><dd><p>在给定目录中发现项目。</p>
<p>将从项目根目录向上遍历目录树，发现所有 <code>pyproject.toml</code>、<code>uv.toml</code> 和 <code>.python-version</code> 文件，项目的虚拟环境（<code>.venv</code>）也是如此。</p>
<p>其他命令行参数（例如相对路径）将相对于当前工作目录进行解析。</p>
<p>如果要完全更改工作目录，请参见 <code>--directory</code>。</p>
<p>此设置在 <code>uv pip</code> 接口中使用时无效。</p>
<p>也可以通过 <code>UV_PROJECT</code> 环境变量设置。</p></dd>
<dt id="uv-tool-audit--quiet"><a href="#uv-tool-audit--quiet"><code>--quiet</code></a>, <code>-q</code></dt><dd><p>使用静默输出。</p>
<p>重复此选项（例如 <code>-qq</code>）将启用完全静默模式，在该模式下 uv 不会向 stdout 写入任何输出。</p>
</dd>
<dt id="uv-tool-audit--service-format"><a href="#uv-tool-audit--service-format"><code>--service-format</code></a> <i>service-format</i></dt><dd><p>用于漏洞查询的服务格式。</p>
<p>每种服务格式都有一个默认 URL，可以通过 <code>--service-url</code> 更改。默认值为：</p>
<ul>
<li>OSV：<a href="https://api.osv.dev/">https://api.osv.dev/</a></li>
</ul>
<p>[默认值：osv]</p><p>可能的值：</p>
<ul>
<li><code>osv</code></li>
</ul></dd>
<dt id="uv-tool-audit--service-url"><a href="#uv-tool-audit--service-url"><code>--service-url</code></a> <i>service-url</i></dt><dd><p>漏洞服务 API 端点的 URL。</p>
<p>如果未提供，将使用所选服务的默认 URL。</p>
<p>该服务需要使用 OSV 协议，除非通过 <code>--service-format</code> 请求了不同的格式。</p>
</dd>
<dt id="uv-tool-audit--system-certs"><a href="#uv-tool-audit--system-certs"><code>--system-certs</code></a></dt><dd><p>是否从平台原生的证书存储加载 TLS 证书 [环境变量：UV_SYSTEM_CERTS=]</p>
<p>默认情况下，uv 使用内置的 Mozilla 根证书，这提高了可移植性和性能（尤其是在 macOS 上）。</p>
<p>但是，在某些情况下，你可能希望使用平台原生的证书存储，尤其是在你依赖系统证书存储中包含的企业信任根（例如用于强制代理）时。</p>
</dd>
<dt id="uv-tool-audit--verbose"><a href="#uv-tool-audit--verbose"><code>--verbose</code></a>, <code>-v</code></dt><dd><p>使用详细输出。</p>
<p>你可以使用 <code>RUST_LOG</code> 环境变量配置细粒度日志记录。（<a href="https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives">https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives</a>）</p>
</dd>
</dl>

### uv tool uninstall
卸载工具

<h3 class="cli-reference">用法</h3>

```
uv tool uninstall [OPTIONS] <NAME>...
```

<h3 class="cli-reference">参数</h3>

<dl class="cli-reference">
<dt id="uv-tool-uninstall--name"><a href="#uv-tool-uninstall--name"><code>NAME</code></a></dt><dd><p>要卸载的工具的名称</p>
</dd>
</dl>

<h3 class="cli-reference">选项</h3>

<dl class="cli-reference">
<dt id="uv-tool-uninstall--all"><a href="#uv-tool-uninstall--all"><code>--all</code></a></dt><dd><p>卸载所有工具</p>
</dd>
<dt id="uv-tool-uninstall--allow-insecure-host"><a href="#uv-tool-uninstall--allow-insecure-host"><code>--allow-insecure-host</code></a>, <code>--trusted-host</code> <i>allow-insecure-host</i></dt><dd><p>允许与主机的非安全连接。</p>
<p>可多次提供。</p>
<p>预期接收主机名（例如 <code>localhost</code>）、主机-端口对（例如 <code>localhost:8080</code>）或 URL（例如 <code>https://localhost</code>）。</p>
<p>警告：此列表中包含的主机将不会对照系统的证书存储进行验证。仅请在来源经过验证的安全网络中使用 <code>--allow-insecure-host</code>，因为它会绕过 SSL 验证，可能使你暴露于中间人攻击。</p>
<p>也可以通过 <code>UV_INSECURE_HOST</code> 环境变量设置。</p></dd>
<dt id="uv-tool-uninstall--cache-dir"><a href="#uv-tool-uninstall--cache-dir"><code>--cache-dir</code></a> <i>cache-dir</i></dt><dd><p>缓存目录的路径。</p>
<p>在 macOS 和 Linux 上默认为 <code>$XDG_CACHE_HOME/uv</code> 或 <code>$HOME/.cache/uv</code>，在 Windows 上默认为 <code>%LOCALAPPDATA%\uv\cache</code>。</p>
<p>要查看缓存目录的位置，请运行 <code>uv cache dir</code>。</p>
<p>也可以通过 <code>UV_CACHE_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-uninstall--color"><a href="#uv-tool-uninstall--color"><code>--color</code></a> <i>color-choice</i></dt><dd><p>控制输出中颜色的使用。</p>
<p>默认情况下，uv 在向终端写入时会自动检测是否支持颜色。</p>
<p>可选值：</p>
<ul>
<li><code>auto</code>：仅在输出到支持颜色的终端或 TTY 时启用彩色输出</li>
<li><code>always</code>：无论检测到的环境如何都启用彩色输出</li>
<li><code>never</code>：禁用彩色输出</li>
</ul></dd>
<dt id="uv-tool-uninstall--config-file"><a href="#uv-tool-uninstall--config-file"><code>--config-file</code></a> <i>config-file</i></dt><dd><p>用于配置的 <code>uv.toml</code> 文件的路径。</p>
<p>虽然 uv 配置可以包含在 <code>pyproject.toml</code> 文件中，但在此上下文中不允许。</p>
<p>也可以通过 <code>UV_CONFIG_FILE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-uninstall--directory"><a href="#uv-tool-uninstall--directory"><code>--directory</code></a> <i>directory</i></dt><dd><p>在运行命令之前切换到给定目录。</p>
<p>相对路径以给定目录为基准解析。</p>
<p>参见 <code>--project</code> 以仅更改项目根目录。</p>
<p>也可以通过 <code>UV_WORKING_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-uninstall--help"><a href="#uv-tool-uninstall--help"><code>--help</code></a>, <code>-h</code></dt><dd><p>显示此命令的简明帮助</p>
</dd>
<dt id="uv-tool-uninstall--managed-python"><a href="#uv-tool-uninstall--managed-python"><code>--managed-python</code></a></dt><dd><p>要求使用由 uv 管理的 Python 版本 [env: UV_MANAGED_PYTHON=]</p>
<p>默认情况下，uv 优先使用由其管理的 Python 版本。但是，如果未安装由 uv 管理的 Python，它将使用系统 Python 版本。此选项禁止使用系统 Python 版本。</p>
</dd>
<dt id="uv-tool-uninstall--no-cache"><a href="#uv-tool-uninstall--no-cache"><code>--no-cache</code></a>, <code>--no-cache-dir</code>, <code>-n</code></dt><dd><p>避免读写缓存，而是在操作期间使用临时目录</p>
<p>也可以通过 <code>UV_NO_CACHE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-uninstall--no-config"><a href="#uv-tool-uninstall--no-config"><code>--no-config</code></a></dt><dd><p>避免查找配置文件（<code>pyproject.toml</code>、<code>uv.toml</code>）。</p>
<p>通常，配置文件会在当前目录、父目录或用户配置目录中发现。</p>
<p>也可以通过 <code>UV_NO_CONFIG</code> 环境变量设置。</p></dd>
<dt id="uv-tool-uninstall--no-managed-python"><a href="#uv-tool-uninstall--no-managed-python"><code>--no-managed-python</code></a></dt><dd><p>禁用由 uv 管理的 Python 版本 [env: UV_NO_MANAGED_PYTHON=]</p>
<p>相反，uv 将在系统上搜索合适的 Python 版本。</p>
</dd>
<dt id="uv-tool-uninstall--no-progress"><a href="#uv-tool-uninstall--no-progress"><code>--no-progress</code></a></dt><dd><p>隐藏所有进度输出 [env: UV_NO_PROGRESS=]</p>
<p>例如，加载指示器或进度条。</p>
</dd>
<dt id="uv-tool-uninstall--no-python-downloads"><a href="#uv-tool-uninstall--no-python-downloads"><code>--no-python-downloads</code></a></dt><dd><p>禁用 Python 的自动下载。</p>
</dd>
<dt id="uv-tool-uninstall--offline"><a href="#uv-tool-uninstall--offline"><code>--offline</code></a></dt><dd><p>禁用网络访问 [env: UV_OFFLINE=]</p>
<p>禁用时，uv 将仅使用本地缓存的数据和本地可用的文件。</p>
</dd>
<dt id="uv-tool-uninstall--project"><a href="#uv-tool-uninstall--project"><code>--project</code></a> <i>project</i></dt><dd><p>在给定目录中发现项目。</p>
<p>所有 <code>pyproject.toml</code>、<code>uv.toml</code> 和 <code>.python-version</code> 文件都将通过从项目根目录向上遍历目录树来发现，项目的虚拟环境（<code>.venv</code>）也是如此。</p>
<p>其他命令行参数（例如相对路径）将相对于当前工作目录解析。</p>
<p>参见 <code>--directory</code> 以完全更改工作目录。</p>
<p>此设置在 <code>uv pip</code> 接口中使用时无效。</p>
<p>也可以通过 <code>UV_PROJECT</code> 环境变量设置。</p></dd>
<dt id="uv-tool-uninstall--quiet"><a href="#uv-tool-uninstall--quiet"><code>--quiet</code></a>, <code>-q</code></dt><dd><p>使用安静输出。</p>
<p>重复此选项（例如 <code>-qq</code>）将启用静默模式，在该模式下 uv 不会向 stdout 写入任何输出。</p>
</dd>
<dt id="uv-tool-uninstall--system-certs"><a href="#uv-tool-uninstall--system-certs"><code>--system-certs</code></a></dt><dd><p>是否从平台的原生证书存储加载 TLS 证书 [env: UV_SYSTEM_CERTS=]</p>
<p>默认情况下，uv 使用捆绑的 Mozilla 根证书，这提高了可移植性和性能（尤其是在 macOS 上）。</p>
<p>但是，在某些情况下，你可能希望使用平台的原生证书存储，尤其是在你依赖包含在系统证书存储中的企业信任根（例如用于强制代理）时。</p>
</dd>
<dt id="uv-tool-uninstall--verbose"><a href="#uv-tool-uninstall--verbose"><code>--verbose</code></a>, <code>-v</code></dt><dd><p>使用详细输出。</p>
<p>你可以使用 <code>RUST_LOG</code> 环境变量配置细粒度日志记录。（<a href="https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives">https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives</a>）</p>
</dd>
</dl>

### uv tool update-shell
确保工具可执行文件目录位于 `PATH` 中。

如果 `PATH` 中不存在工具可执行文件目录，uv 将尝试将其添加到相关的 shell 配置文件中。

如果 shell 配置文件中已经包含将该可执行文件目录添加到路径的说明，但该目录不在 `PATH` 中，uv 将报错退出。

工具可执行文件目录根据 XDG 标准确定，可通过 `uv tool dir --bin` 获取。

<h3 class="cli-reference">用法</h3>

```
uv tool update-shell [OPTIONS]
```

<h3 class="cli-reference">选项</h3>

<dl class="cli-reference">
<dt id="uv-tool-update-shell--allow-insecure-host"><a href="#uv-tool-update-shell--allow-insecure-host"><code>--allow-insecure-host</code></a>, <code>--trusted-host</code> <i>allow-insecure-host</i></dt><dd><p>允许与主机建立不安全的连接。</p>
<p>可以多次提供。</p>
<p>期望接收主机名（例如 <code>localhost</code>）、主机-端口对（例如 <code>localhost:8080</code>）或 URL（例如 <code>https://localhost</code>）。</p>
<p>警告：此列表中的主机不会根据系统的证书存储进行验证。仅应在来源可靠的安全网络中使用 <code>--allow-insecure-host</code>，因为它会绕过 SSL 验证，可能使你面临 MITM 攻击。</p>
<p>也可通过 <code>UV_INSECURE_HOST</code> 环境变量设置。</p></dd>
<dt id="uv-tool-update-shell--cache-dir"><a href="#uv-tool-update-shell--cache-dir"><code>--cache-dir</code></a> <i>cache-dir</i></dt><dd><p>缓存目录的路径。</p>
<p>在 macOS 和 Linux 上默认为 <code>$XDG_CACHE_HOME/uv</code> 或 <code>$HOME/.cache/uv</code>，在 Windows 上默认为 <code>%LOCALAPPDATA%\uv\cache</code>。</p>
<p>要查看缓存目录的位置，请运行 <code>uv cache dir</code>。</p>
<p>也可通过 <code>UV_CACHE_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-update-shell--color"><a href="#uv-tool-update-shell--color"><code>--color</code></a> <i>color-choice</i></dt><dd><p>控制输出中颜色的使用。</p>
<p>默认情况下，uv 在写入终端时会自动检测对颜色的支持。</p>
<p>可能的值：</p>
<ul>
<li><code>auto</code>：仅在输出到支持的颜色终端或 TTY 时启用彩色输出</li>
<li><code>always</code>：无论检测到的环境如何，都启用彩色输出</li>
<li><code>never</code>：禁用彩色输出</li>
</ul></dd>
<dt id="uv-tool-update-shell--config-file"><a href="#uv-tool-update-shell--config-file"><code>--config-file</code></a> <i>config-file</i></dt><dd><p>用于配置的 <code>uv.toml</code> 文件的路径。</p>
<p>虽然 uv 配置可以包含在 <code>pyproject.toml</code> 文件中，但在当前上下文中不允许这样做。</p>
<p>也可通过 <code>UV_CONFIG_FILE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-update-shell--directory"><a href="#uv-tool-update-shell--directory"><code>--directory</code></a> <i>directory</i></dt><dd><p>在运行命令之前切换到给定目录。</p>
<p>相对路径将以给定目录为基准进行解析。</p>
<p>如果只想更改项目根目录，请参见 <code>--project</code>。</p>
<p>也可通过 <code>UV_WORKING_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-update-shell--help"><a href="#uv-tool-update-shell--help"><code>--help</code></a>, <code>-h</code></dt><dd><p>显示此命令的简明帮助</p></dd>
<dt id="uv-tool-update-shell--managed-python"><a href="#uv-tool-update-shell--managed-python"><code>--managed-python</code></a></dt><dd><p>要求使用 uv 管理的 Python 版本 [env: UV_MANAGED_PYTHON=]</p>
<p>默认情况下，uv 优先使用它管理的 Python 版本。但是，如果未安装 uv 管理的 Python，它将使用系统 Python 版本。此选项禁用系统 Python 版本的使用。</p></dd>
<dt id="uv-tool-update-shell--no-cache"><a href="#uv-tool-update-shell--no-cache"><code>--no-cache</code></a>, <code>--no-cache-dir</code>, <code>-n</code></dt><dd><p>避免从缓存读取或向缓存写入，而是在操作期间使用临时目录</p>
<p>也可通过 <code>UV_NO_CACHE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-update-shell--no-config"><a href="#uv-tool-update-shell--no-config"><code>--no-config</code></a></dt><dd><p>避免发现配置文件（<code>pyproject.toml</code>、<code>uv.toml</code>）。</p>
<p>通常，配置文件会在当前目录、父目录或用户配置目录中发现。</p>
<p>也可通过 <code>UV_NO_CONFIG</code> 环境变量设置。</p></dd>
<dt id="uv-tool-update-shell--no-managed-python"><a href="#uv-tool-update-shell--no-managed-python"><code>--no-managed-python</code></a></dt><dd><p>禁用 uv 管理的 Python 版本 [env: UV_NO_MANAGED_PYTHON=]</p>
<p>相反，uv 将在系统上搜索合适的 Python 版本。</p></dd>
<dt id="uv-tool-update-shell--no-progress"><a href="#uv-tool-update-shell--no-progress"><code>--no-progress</code></a></dt><dd><p>隐藏所有进度输出 [env: UV_NO_PROGRESS=]</p>
<p>例如，旋转指示器或进度条。</p></dd>
<dt id="uv-tool-update-shell--no-python-downloads"><a href="#uv-tool-update-shell--no-python-downloads"><code>--no-python-downloads</code></a></dt><dd><p>禁用 Python 的自动下载。</p></dd>
<dt id="uv-tool-update-shell--offline"><a href="#uv-tool-update-shell--offline"><code>--offline</code></a></dt><dd><p>禁用网络访问 [env: UV_OFFLINE=]</p>
<p>禁用后，uv 将仅使用本地缓存的数据和本地可用的文件。</p></dd>
<dt id="uv-tool-update-shell--project"><a href="#uv-tool-update-shell--project"><code>--project</code></a> <i>project</i></dt><dd><p>在给定目录中发现项目。</p>
<p>通过从项目根目录向上遍历目录树，可以发现所有 <code>pyproject.toml</code>、<code>uv.toml</code> 和 <code>.python-version</code> 文件，以及项目的虚拟环境（<code>.venv</code>）。</p>
<p>其他命令行参数（例如相对路径）将相对于当前工作目录解析。</p>
<p>要完全更改工作目录，请参见 <code>--directory</code>。</p>
<p>在 <code>uv pip</code> 接口中使用时，此设置无效。</p>
<p>也可通过 <code>UV_PROJECT</code> 环境变量设置。</p></dd>
<dt id="uv-tool-update-shell--quiet"><a href="#uv-tool-update-shell--quiet"><code>--quiet</code></a>, <code>-q</code></dt><dd><p>使用静默输出。</p>
<p>重复使用此选项（例如 <code>-qq</code>）将启用静默模式，在此模式下 uv 不会向 stdout 写入任何输出。</p></dd>
<dt id="uv-tool-update-shell--system-certs"><a href="#uv-tool-update-shell--system-certs"><code>--system-certs</code></a></dt><dd><p>是否从平台的原生证书存储加载 TLS 证书 [env: UV_SYSTEM_CERTS=]</p>
<p>默认情况下，uv 使用捆绑的 Mozilla 根证书，这提高了可移植性和性能（尤其是在 macOS 上）。</p>
<p>但是，在某些情况下，你可能希望使用平台的原生证书存储，尤其是当你依赖系统证书存储中包含的企业信任根（例如，用于强制代理）时。</p></dd>
<dt id="uv-tool-update-shell--verbose"><a href="#uv-tool-update-shell--verbose"><code>--verbose</code></a>, <code>-v</code></dt><dd><p>使用详细输出。</p>
<p>你可以使用 <code>RUST_LOG</code> 环境变量配置细粒度日志记录。（<a href="https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives">https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives</a>）</p></dd>
</dl>

### uv tool dir
显示 uv 工具目录的路径。

工具目录用于存储已安装工具的环境和元数据。

默认情况下，工具存储在 uv 数据目录中：在 Unix 上为 `$XDG_DATA_HOME/uv/tools` 或 `$HOME/.local/share/uv/tools`，在 Windows 上为 `%APPDATA%\uv\data\tools`。

工具安装目录可以通过 `$UV_TOOL_DIR` 覆盖。

若要查看 uv 安装可执行文件的目录，请改用 `--bin` 标志。

<h3 class="cli-reference">用法</h3>

```
uv tool dir [OPTIONS]
```

<h3 class="cli-reference">选项</h3>

<dl class="cli-reference">
<dt id="uv-tool-dir--allow-insecure-host"><a href="#uv-tool-dir--allow-insecure-host"><code>--allow-insecure-host</code></a>, <code>--trusted-host</code> <i>allow-insecure-host</i></dt><dd><p>允许与主机建立不安全的连接。</p>
<p>可多次指定。</p>
<p>接受主机名（例如 <code>localhost</code>）、主机-端口对（例如 <code>localhost:8080</code>）或 URL（例如 <code>https://localhost</code>）。</p>
<p>警告：不会根据系统证书存储来验证此列表中包含的主机。仅在具有已验证来源的安全网络中使用 <code>--allow-insecure-host</code>，因为它会绕过 SSL 验证，并可能使你遭受 MITM 攻击。</p>
<p>也可以通过 <code>UV_INSECURE_HOST</code> 环境变量设置。</p></dd>
<dt id="uv-tool-dir--bin"><a href="#uv-tool-dir--bin"><code>--bin</code></a></dt><dd><p>显示 <code>uv tool</code> 将把可执行文件安装到的目录。</p>
<p>默认情况下，<code>uv tool dir</code> 显示的是工具 Python 环境本身安装到的目录，而不是包含已链接可执行文件的目录。</p>
<p>工具可执行文件目录根据 XDG 标准确定，并按优先顺序从以下环境变量推导得出：</p>
<ul>
<li><code>$UV_TOOL_BIN_DIR</code></li>
<li><code>$XDG_BIN_HOME</code></li>
<li><code>$XDG_DATA_HOME/../bin</code></li>
<li><code>$HOME/.local/bin</code></li>
</ul>
</dd>
<dt id="uv-tool-dir--cache-dir"><a href="#uv-tool-dir--cache-dir"><code>--cache-dir</code></a> <i>cache-dir</i></dt><dd><p>缓存目录的路径。</p>
<p>在 macOS 和 Linux 上默认为 <code>$XDG_CACHE_HOME/uv</code> 或 <code>$HOME/.cache/uv</code>，在 Windows 上默认为 <code>%LOCALAPPDATA%\uv\cache</code>。</p>
<p>要查看缓存目录的位置，请运行 <code>uv cache dir</code>。</p>
<p>也可以通过 <code>UV_CACHE_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-dir--color"><a href="#uv-tool-dir--color"><code>--color</code></a> <i>color-choice</i></dt><dd><p>控制输出中颜色的使用。</p>
<p>默认情况下，uv 在写入终端时会自动检测是否支持颜色。</p>
<p>可能的值：</p>
<ul>
<li><code>auto</code>：仅当输出指向支持颜色的终端或 TTY 时启用彩色输出</li>
<li><code>always</code>：无论检测到的环境如何，都启用彩色输出</li>
<li><code>never</code>：禁用彩色输出</li>
</ul></dd>
<dt id="uv-tool-dir--config-file"><a href="#uv-tool-dir--config-file"><code>--config-file</code></a> <i>config-file</i></dt><dd><p>用于配置的 <code>uv.toml</code> 文件的路径。</p>
<p>虽然 uv 配置可以包含在 <code>pyproject.toml</code> 文件中，但在此上下文中不允许这样做。</p>
<p>也可以通过 <code>UV_CONFIG_FILE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-dir--directory"><a href="#uv-tool-dir--directory"><code>--directory</code></a> <i>directory</i></dt><dd><p>在运行命令之前切换到给定目录。</p>
<p>相对路径以给定目录为基准进行解析。</p>
<p>参见 <code>--project</code>，仅更改项目根目录。</p>
<p>也可以通过 <code>UV_WORKING_DIR</code> 环境变量设置。</p></dd>
<dt id="uv-tool-dir--help"><a href="#uv-tool-dir--help"><code>--help</code></a>, <code>-h</code></dt><dd><p>显示此命令的简明帮助</p>
</dd>
<dt id="uv-tool-dir--managed-python"><a href="#uv-tool-dir--managed-python"><code>--managed-python</code></a></dt><dd><p>要求使用 uv 管理的 Python 版本 [env: UV_MANAGED_PYTHON=]</p>
<p>默认情况下，uv 优先使用其管理的 Python 版本。但是，如果未安装 uv 管理的 Python，它将使用系统 Python 版本。此选项禁用系统 Python 版本的使用。</p>
</dd>
<dt id="uv-tool-dir--no-cache"><a href="#uv-tool-dir--no-cache"><code>--no-cache</code></a>, <code>--no-cache-dir</code>, <code>-n</code></dt><dd><p>避免读取或写入缓存，而是在操作期间使用临时目录</p>
<p>也可以通过 <code>UV_NO_CACHE</code> 环境变量设置。</p></dd>
<dt id="uv-tool-dir--no-config"><a href="#uv-tool-dir--no-config"><code>--no-config</code></a></dt><dd><p>避免发现配置文件（<code>pyproject.toml</code>、<code>uv.toml</code>）。</p>
<p>通常，配置文件会在当前目录、父目录或用户配置目录中发现。</p>
<p>也可以通过 <code>UV_NO_CONFIG</code> 环境变量设置。</p></dd>
<dt id="uv-tool-dir--no-managed-python"><a href="#uv-tool-dir--no-managed-python"><code>--no-managed-python</code></a></dt><dd><p>禁用使用 uv 管理的 Python 版本 [env: UV_NO_MANAGED_PYTHON=]</p>
<p>相反，uv 将搜索系统上合适的 Python 版本。</p>
</dd>
<dt id="uv-tool-dir--no-progress"><a href="#uv-tool-dir--no-progress"><code>--no-progress</code></a></dt><dd><p>隐藏所有进度输出 [env: UV_NO_PROGRESS=]</p>
<p>例如，旋转指示器或进度条。</p>
</dd>
<dt id="uv-tool-dir--no-python-downloads"><a href="#uv-tool-dir--no-python-downloads"><code>--no-python-downloads</code></a></dt><dd><p>禁用自动下载 Python。</p>
</dd>
<dt id="uv-tool-dir--offline"><a href="#uv-tool-dir--offline"><code>--offline</code></a></dt><dd><p>禁用网络访问 [env: UV_OFFLINE=]</p>
<p>禁用网络访问后，uv 将仅使用本地缓存的数据和本地可用的文件。</p>
</dd>
<dt id="uv-tool-dir--project"><a href="#uv-tool-dir--project"><code>--project</code></a> <i>project</i></dt><dd><p>在给定目录中发现项目。</p>
<p>所有 <code>pyproject.toml</code>、<code>uv.toml</code> 和 <code>.python-version</code> 文件，以及项目的虚拟环境（<code>.venv</code>），都将通过从项目根目录向上遍历目录树来发现。</p>
<p>其他命令行参数（例如相对路径）将相对于当前工作目录解析。</p>
<p>参见 <code>--directory</code> 以完全更改工作目录。</p>
<p>此设置在 <code>uv pip</code> 接口中使用时无效。</p>
<p>也可以通过 <code>UV_PROJECT</code> 环境变量设置。</p></dd>
<dt id="uv-tool-dir--quiet"><a href="#uv-tool-dir--quiet"><code>--quiet</code></a>, <code>-q</code></dt><dd><p>使用静默输出。</p>
<p>重复此选项（例如 <code>-qq</code>）将启用静默模式，在该模式下 uv 不会向 stdout 写入任何输出。</p>
</dd>
<dt id="uv-tool-dir--system-certs"><a href="#uv-tool-dir--system-certs"><code>--system-certs</code></a></dt><dd><p>是否从平台的原生证书存储加载 TLS 证书 [env: UV_SYSTEM_CERTS=]</p>
<p>默认情况下，uv 使用捆绑的 Mozilla 根证书，这提高了可移植性和性能（尤其是在 macOS 上）。</p>
<p>但是，在某些情况下，你可能希望使用平台的原生证书存储，特别是当你依赖系统证书存储中包含的企业信任根（例如用于强制代理）时。</p>
</dd>
<dt id="uv-tool-dir--verbose"><a href="#uv-tool-dir--verbose"><code>--verbose</code></a>, <code>-v</code></dt><dd><p>使用详细输出。</p>
<p>你可以使用 <code>RUST_LOG</code> 环境变量配置细粒度日志记录。（<a href="https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives">https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html#directives</a>）</p>
</dd>
</dl>

