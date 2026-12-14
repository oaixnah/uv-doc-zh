---
title: 在 GitHub Actions 中使用 uv
description: 在 GitHub Actions 中使用 uv 的完整指南，涵盖安装配置、Python 版本管理、依赖缓存、私有仓库访问以及发布到 PyPI 等 CI/CD 最佳实践。
---

# 在 GitHub Actions 中使用 uv {#using-uv-in-github-actions}

## 安装 {#installation}

在 GitHub Actions 中使用 uv 时，我们推荐使用官方的
[`astral-sh/setup-uv`](https://github.com/astral-sh/setup-uv) action，它可以安装 uv、将其添加到
PATH、（可选）持久化缓存等，并支持所有 uv 支持的平台。

默认情况下，`astral-sh/setup-uv` 会安装最新的 uv 版本。

对大多数用户，我们推荐设置 `version: latest-known`，以安装锁定的 action 已内置校验和的最新 uv 版本。启用 `require-checksums: true` 后，如果该 action 没有适用于运行器平台的校验和，安装将失败。

```yaml title="example.yml" hl_lines="11-15"
name: Example

jobs:
  uv-example:
    name: python
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: Install uv
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: latest-known
          require-checksums: true
```

你也可以将 uv 锁定到特定版本：

```yaml title="example.yml" hl_lines="14"
name: Example

jobs:
  uv-example:
    name: python
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: Install uv
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: "0.13.9"
          require-checksums: true
```

## 设置 Python {#setting-up-python}

可以使用 `python install` 命令安装 Python：

```yaml title="example.yml" hl_lines="17 18"
name: Example

jobs:
  uv-example:
    name: python
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: Install uv
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: latest-known
          require-checksums: true

      - name: Set up Python
        run: uv python install
```

这将遵循项目中锁定的 Python 版本。

或者，也可以使用 GitHub 官方的 `setup-python` action。这种方式可能更快，因为
GitHub 会将 Python 版本与 runner 一起缓存。

设置
[`python-version-file`](https://github.com/actions/setup-python/blob/main/docs/advanced-usage.md#using-the-python-version-file-input)
选项以使用项目中锁定的版本：

```yaml title="example.yml" hl_lines="14"
name: Example

jobs:
  uv-example:
    name: python
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: "Set up Python"
        uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7.0.0
        with:
          python-version-file: ".python-version"

      - name: Install uv
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: latest-known
          require-checksums: true
```

或者，指定 `pyproject.toml` 文件以忽略锁定版本，使用与项目 `requires-python` 约束兼容的最新版本：

```yaml title="example.yml" hl_lines="14"
name: Example

jobs:
  uv-example:
    name: python
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: "Set up Python"
        uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7.0.0
        with:
          python-version-file: "pyproject.toml"

      - name: Install uv
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: latest-known
          require-checksums: true
```

## 多 Python 版本 {#multiple-python-versions}

当使用矩阵（matrix）来测试多个 Python 版本时，通过 `astral-sh/setup-uv` 设置 Python 版本，
这将覆盖 `pyproject.toml` 或 `.python-version` 文件中的 Python 版本规范：

```yaml title="example.yml" hl_lines="20"
jobs:
  build:
    name: continuous-integration
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version:
          - "3.10"
          - "3.11"
          - "3.12"

    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: Install uv and set the Python version
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: latest-known
          require-checksums: true
          python-version: ${{ matrix.python-version }}
```

如果不使用 `setup-uv` action，可以设置 `UV_PYTHON` 环境变量：

```yaml title="example.yml" hl_lines="12"
jobs:
  build:
    name: continuous-integration
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version:
          - "3.10"
          - "3.11"
          - "3.12"
    env:
      UV_PYTHON: ${{ matrix.python-version }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
```

## 同步和运行 {#syncing-and-running}

安装好 uv 和 Python 之后，可以使用 `uv sync` 安装项目，并使用 `uv run` 在环境中运行命令：

```yaml title="example.yml" hl_lines="17 18 20-22"
name: Example

jobs:
  uv-example:
    name: python
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: Install uv
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: latest-known
          require-checksums: true

      - name: Install the project
        run: uv sync --locked --all-extras --dev

      - name: Run tests
        # 例如，使用 `pytest`
        run: uv run pytest tests
```

!!! tip

    [`UV_PROJECT_ENVIRONMENT` 设置](../../concepts/projects/config.md#project-environment-path)可
    用于将依赖安装到系统 Python 环境中，而不是创建虚拟环境。

## 缓存 {#caching}

在多次工作流运行之间存储 uv 的缓存可以提高 CI 效率。

[`astral-sh/setup-uv`](https://github.com/astral-sh/setup-uv) 内置了持久化缓存的支持：

```yaml title="example.yml"
- name: Enable caching
  uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
  with:
    version: latest-known
    require-checksums: true
    enable-cache: true
```

或者，你也可以使用 `actions/cache` action 手动管理缓存：

```yaml title="example.yml"
jobs:
  install_job:
    env:
      # 为 uv 缓存配置一个固定位置
      UV_CACHE_DIR: /tmp/.uv-cache

    steps:
      # ... 设置 Python 和 uv 的步骤 ...

      - name: Restore uv cache
        uses: actions/cache@55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0
        with:
          path: /tmp/.uv-cache
          key: uv-${{ runner.os }}-${{ hashFiles('uv.lock') }}
          restore-keys: |
            uv-${{ runner.os }}-${{ hashFiles('uv.lock') }}
            uv-${{ runner.os }}

      # ... 安装包、运行测试等步骤 ...

      - name: Minimize uv cache
        run: uv cache prune --ci
```

`uv cache prune --ci` 命令用于减小缓存大小，并针对 CI 进行了优化。
其对性能的影响取决于所安装的包。

!!! tip

    如果使用 `uv pip`，请在缓存键中使用 `requirements.txt` 而不是 `uv.lock`。

!!! note

    [post-job-hook]: https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/running-scripts-before-or-after-a-job

    当使用非临时性的自托管 runner 时，默认缓存目录可能会无限增长。
    在这种情况下，在作业之间共享缓存可能不是最优选择。相反，可以将缓存
    移到 GitHub Workspace 内部，并使用
    [Post Job Hook][post-job-hook] 在作业完成后将其删除。

    ```yaml
    install_job:
      env:
        # 为 uv 缓存配置一个相对路径
        UV_CACHE_DIR: ${{ github.workspace }}/.cache/uv
    ```

    使用 post job hook 需要在自托管 runner 上将 `ACTIONS_RUNNER_HOOK_JOB_STARTED` 环境
    变量设置为清理脚本的路径，例如下面所示的脚本。

    ```sh title="clean-uv-cache.sh"
    #!/usr/bin/env sh
    uv cache clean
    ```

## 使用 `uv pip` {#using-uv-pip}

如果使用 `uv pip` 接口而非 uv 项目接口，uv 默认需要一个虚拟环境。
要允许将包安装到系统环境中，可以在所有 `uv` 调用中使用 `--system` 标志，或设置 `UV_SYSTEM_PYTHON` 变量。

`UV_SYSTEM_PYTHON` 变量可以在不同作用域中定义。

在顶层定义以对整个工作流生效：

```yaml title="example.yml"
env:
  UV_SYSTEM_PYTHON: 1

jobs: ...
```

或者，针对工作流中的特定作业：

```yaml title="example.yml"
jobs:
  install_job:
    env:
      UV_SYSTEM_PYTHON: 1
    ...
```

或者，针对作业中的特定步骤：

```yaml title="example.yml"
steps:
  - name: Install requirements
    run: uv pip install -r requirements.txt
    env:
      UV_SYSTEM_PYTHON: 1
```

要重新退出系统模式，可以在任何 uv 调用中使用 `--no-system` 标志。

## 私有仓库 {#private-repos}

如果你的项目[依赖](../../concepts/projects/dependencies.md#git)私有 GitHub 仓库，
你需要配置一个[个人访问令牌（personal access token，PAT）][PAT]以允许 uv 获取它们。

创建具有私有仓库读取权限的 PAT 后，将其添加为[仓库密钥（repository secret）][repository secret]。

然后，你可以使用 [`gh`](https://cli.github.com/) CLI（默认安装在 GitHub Actions
runner 中）来配置
[Git 凭据助手（credential helper）](../../concepts/authentication/git.md#git-credential-helpers)，以便对 `github.com` 上托管的仓库使用 PAT 进行查询。

例如，如果你将仓库密钥命名为 `MY_PAT`：

```yaml title="example.yml"
steps:
  - name: Register the personal access token
    run: echo "${{ secrets.MY_PAT }}" | gh auth login --with-token
  - name: Configure the Git credential helper
    run: gh auth setup-git
```

[PAT]:
  https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
[repository secret]:
  https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions#creating-secrets-for-a-repository

## 发布到 PyPI {#publishing-to-pypi}

可以使用 uv 从 GitHub Actions 构建并将你的包发布到 PyPI。我们在
[astral-sh/trusted-publishing-examples](https://github.com/astral-sh/trusted-publishing-examples)
中提供了一个独立示例。该工作流使用[可信发布（Trusted Publishing）](https://docs.pypi.org/trusted-publishers/)，因此无需配置任何凭据。

在示例工作流中，我们使用一个脚本来测试源分发包（source distribution）和 wheel 是否都能正常工作，以及是否遗漏了任何文件。此步骤为推荐步骤，但并非必须。

!!! important

    该示例工作流使用两个独立的作业（`build` 和 `publish`），使发布步骤（可通过 `id-token: write` 访问发布凭据）不会与构建步骤共享其权限。这缩小了供应链攻击的攻击面。

```yaml title=".github/workflows/release.yml"
name: "Publish release to PyPI"

on:
  push:
    tags:
      # 在版本标签上发布，例如 v0.1.0
      - "v[0-9]+.[0-9]+.[0-9]+"
      - "v[0-9]+.[0-9]+.[0-9]+rc[0-9]+"
      - "v[0-9]+.[0-9]+.[0-9]+[ab][0-9]+"

jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - name: Checkout
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false

      - name: Install uv
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: latest-known
          require-checksums: true
          enable-cache: false

      - name: Build
        run: uv build

      # 可选但推荐：对分发包运行冒烟测试
      - name: Smoke test (wheel)
        run: uv run --isolated --no-project --with dist/*.whl tests/smoke_test.py
      - name: Smoke test (source distribution)
        run: uv run --isolated --no-project --with dist/*.tar.gz tests/smoke_test.py

      - name: Upload distributions as artifacts
        uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a # v7.0.1
        with:
          name: dist
          path: dist/

  publish:
    needs:
      - build
    runs-on: ubuntu-latest
    environment:
      name: pypi
    permissions:
      id-token: write
    steps:
      - name: Install uv
        uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d # v10.4.0
        with:
          version: latest-known
          require-checksums: true
          enable-cache: false

      - name: Download distributions artifact
        uses: actions/download-artifact@3e5f45b2cfb9172054b4087a40e8e0b5a5461e7c # v8.0.1
        with:
          name: dist
          path: dist/

      - name: Generate PEP 740 attestations
        uses: astral-sh/attest-action@39b6ce43875c196a579e31635b11aa2a2036384a # v0.0.7

      - name: Publish
        run: uv publish
```


![GitHub 设置对话框，显示如何在 "Settings" -> "Environments" 下添加 "pypi" 环境](../../assets/github-add-environment.png)

在 PyPI 项目的 "Publishing" 设置中添加一个[可信发布者（trusted publisher）](https://docs.pypi.org/trusted-publishers/adding-a-publisher/)。
确保所有字段与你的 GitHub 配置匹配。

在 PyPI 项目的 "Publishing" 设置中添加一个[可信发布者（Trusted Publisher）](https://docs.pypi.org/trusted-publishers/adding-a-publisher/)。
确保所有字段与你的 GitHub 配置匹配。

保存后：

![PyPI 项目发布设置对话框，显示已配置的可信发布设置](../../assets/pypi-with-trusted-publisher.png)

最后，创建一个发布标签并推送。确保它以 `v` 开头以匹配工作流中的模式。

```console
$ git tag -a v0.1.0 -m v0.1.0
$ git push --tags
```
