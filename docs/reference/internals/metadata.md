---
subtitle: Workspace Metadata
description: 本文介绍 uv workspace metadata 命令的用法，详细说明其导出的 JSON 依赖图结构，包括 5 种节点类型（script、workspace、package、extra、group）、多版本处理策略、冲突检测机制，以及通过标记（marker）进行平台特定依赖解析的最佳实践。
---

# 工作区元数据（Workspace Metadata）
`uv workspace metadata` 将 uv 掌握的关于工作区或 PEP 723 脚本的信息导出为 JSON，以便其他工具使用。如果你需要访问 `uv.lock` 或脚本锁文件中的信息，请优先使用此命令的输出：锁文件格式并不保证稳定。通过 `--script path/to/script.py` 参数可以请求脚本的元数据。

通过 `--sync` 可以在收集模块归属信息之前安装所选的包。同步默认会保留无关的已安装包；添加 `--exact` 可将其移除。

主要结构是 `"resolution"` 字段，其中包含 `uv.lock` 所编码的依赖图（dependency graph），包含精确的包版本。

图的边（edge）是每个节点定义的 `dependencies`。安装该节点时也必须安装这些依赖，并递归包括它们的 `dependencies`。在此图中遇到循环是正常的。每个依赖条目将包含一个 `id` 用于引用所指向的节点，以及一个可选的 `marker`，用于[指定该依赖在哪些平台上需要](https://packaging.python.org/en/latest/specifications/dependency-specifiers/#dependency-specifiers)（如果没有标记，则该依赖始终需要）。

图中源自包的节点由包 `name`（名称）、`version`（版本）、`source`（来源）和 `kind`（类型）唯一标识。脚本和工作区节点由其路径标识。工作区根依赖组节点由其组名和工作区路径标识。所有节点 id 应被视为不透明（opaque）的。

图中有 5 种节点类型：

- `"script"` -- PEP 723 脚本及其直接依赖
- `"workspace"` -- 工作区根及其工作区专属依赖组
- `"package"` -- 包本身
- `{ "extra": "extraname" }` -- 包定义的额外依赖（extra）
- `{ "group": "groupname" }` -- 包或工作区根定义的依赖组

（未来我们将为[构建环境](../../concepts/projects/config.md#build-isolation)的依赖添加 "build" 节点。）

如果你想安装 `mypackage`，找到其 `"kind": "package"` 节点。该节点还将包含其 sdist、wheel、额外依赖（`optional_dependencies`）和依赖组（`dependency_groups`）的信息。

如果你想安装 `mypackage[myextra]`，则找到 `mypackage` 对应 `"kind": { "extra": "myextra" }` 的节点（该节点将始终依赖于 `mypackage`）。如果你想安装 `mypackage[extra1, extra2]`，则找到 `mypackage[extra1]` 和 `mypackage[extra2]` 对应的两个节点。

如果你想安装依赖组 `mypackage:mygroup`，则找到 `mypackage` 对应 `"kind": { "group": "mygroup" }` 的节点（该节点 _不会_ 依赖于 `mypackage`，因为依赖组只是你在处理包本身时可能需要的依赖列表）。

如果工作区根定义了依赖组但其本身不是一个包，则其 `"workspace"` 节点通过 `dependency_groups` 提供相应的组节点 id。

## 已安装的包 {#installed-packages}
当环境存在时，`environment.packages` 是其已安装发行版的清单，包括那些未出现在锁文件中的发行版。每个条目包含已安装的名称、版本、元数据路径和可编辑状态。

已安装的发行版会按规范化名称与所选解析中的包进行匹配。匹配到的条目随后使用该包的解析节点 ID。条目的 `version` 报告实际安装的版本；节点 ID 应视为不透明。

`modules` 将可导入的模块名映射到对象，这些对象的 `owners` 数组包含指向 `environment.packages` 的 `package_id` 引用。不在所选解析中的包，其 ID 不会出现在 `resolution` 中。该映射为空时会被省略。

## 处理同一包的多个版本

一个包的两个版本不能安装到同一个 Python 环境中，但依赖图可能仍包含同一包的多个版本。这可能由两种不同原因导致。

第一种方式是[不同平台](https://packaging.python.org/en/latest/specifications/dependency-specifiers/#dependency-specifiers)有冲突的需求，迫使使用不同的包版本。

第二种方式是当工作区存在[冲突](../../concepts/resolution.md#conflicting-dependencies)时，意味着某些工作区成员或其额外依赖是互斥的，同一时间只能安装其中一个。关于冲突的信息可以在顶层的 `conflicts` 字段中找到。

我们提供的具体保证是：**对于任何具体的[标记](https://packaging.python.org/en/latest/specifications/dependency-specifiers/#dependency-specifiers)选择，如果你选择了一组没有[冲突](../../concepts/resolution.md#conflicting-dependencies)的包进行安装，那么最终要安装的包集合中将不会包含同一包的多个版本**。

如果你只想获取"此工作区使用的所有 pydantic 版本"，可以遍历节点列表并收集每个实例。然而，如果你想专门分析图并获取实际的解析结果，则可能需要查阅 `conflicts` 并了解如何为特定平台解析 `markers`。

在处理同一包的多个版本时，避免错误的最佳方法是将对依赖图的查询根植于工作区根、工作区成员或请求的脚本的操作上。这些是图的自然入口点，可以为诸如"安装工作区 `dev` 组"、"安装 `member1` 和 `member2[extra]`"或"安装此脚本声明的依赖"等操作提供一致的响应。

另一种表述方式是：尽可能避免通过遍历 `resolution` 对象来查找节点。只使用元数据其他部分提供的 id 来像访问映射（map）一样访问 `resolution`。对于工作区，工作区根是 `workspace.id`，包入口点列在 `members` 数组中。对于脚本，初始 id 是 `script.id`。从那里你可以通过跟随依赖边递归地发现其他包。

因此，与其直接在依赖图中查找 anyio 的节点，不如先决定要分析哪些工作区成员，就好像它们即将被安装一样。在遍历你要安装的依赖项的 `dependencies` 时，你可能会访问到 anyio 的一个实例，这就是你应该使用的那个。如果你访问到多个 anyio 实例，则意味着你选择了一组有冲突的待安装项，而 uv 永远不会选择这样的组合。

因此，如果你想分析安装工作区成员 `mypackage` 的 `dev` 依赖组，大致如下：

```python
member = find_by_name(metadata.members, "mypackage")
member_node = metadata.resolution[member.id]
group = find_by_name(member_node.dependency_groups, "dev")
group_node = metadata.resolution[group.id]
visit(metadata, [group_node])
```

对于工作区根上定义的依赖组，通过工作区节点查找：

```python
workspace_node = metadata.resolution[metadata.workspace.id]
group = find_by_name(workspace_node.dependency_groups, "dev")
group_node = metadata.resolution[group.id]
visit(metadata, [group_node])
```

如果你想分析两个特定工作区成员一起安装的情况，大致如下：

```python
to_analyze = []
for member_name in ["package1", "package2"]:
    member = find_by_name(metadata.members, member_name)
    member_node = metadata.resolution[member.id]
    to_analyze.append(member_node)
visit(metadata, to_analyze)
```

对于脚本，以完全相同的方式从其解析节点开始：

```python
script_node = metadata.resolution[metadata.script.id]
visit(metadata, [script_node])
```

其中 `visit` 是你喜欢的图遍历算法，例如深度优先搜索（depth-first search）：

```python
def visit(metadata: UvMetadata, to_analyze: list[Node]):
    visited = set()
    while len(to_analyze) > 0:
        node = to_analyze.pop()

        # 通过避免重复访问节点来处理循环
        if node.id in visited:
            continue
        visited.add(node.id)

        # 我们还需要分析其依赖项
        for dependency in node.dependencies:
            # 仅当边满足目标平台的标记时才跟随
            if dependency.marker and not satisfies(platform, dependency.marker):
                continue
            to_analyze.append(metadata.resolution[dependency.id])

        # 分析我们遇到的每个包节点
        if node.kind == "package":
            print(node.name, node.version, node.source)
```

## 模式（Schema）

使用 `uv workspace metadata --output-version preview` 请求 `preview` 模式。它目前是唯一受支持的版本。如果省略该标志或请求不受支持的版本，uv 会返回其支持的最新模式。`schema.version` 字段标识返回的版本。

当该格式最终确定时，将提供完整的 JSON 模式。

以下是一个带注释的、人类可读的示例：

```js
{
  // Information about the schema of this output
  "schema": {
    // The version of this output, currently "preview"
    "version": "preview"
  },
  // The directory the uv.lock can be found in
  "workspace_root": "/workspace",
  // Information about the environment, available when an environment exists or `--sync` is used
  "environment": {
    // The absolute path to the environment root
    "root": "/workspace/.venv",
    // Information about the Python interpreter in the environment
    "python": {
      // The absolute path to the Python executable
      "path": "/workspace/.venv/bin/python",
      // The full Python version
      "version": "3.12.12",
      // The Python implementation name
      "implementation": "cpython"
    },
    // Installed distributions, keyed by opaque node IDs
    "packages": {
      "idna==3.10@unmanaged+/workspace/.venv/lib/python3.12/site-packages/idna-3.10.dist-info": {
        "name": "idna",
        "version": "3.10",
        "path": "/workspace/.venv/lib/python3.12/site-packages/idna-3.10.dist-info",
        "editable": false
      }
    }
  },
  // Information about the script target, only present with `--script`.
  // Workspace metadata uses `workspace` and `members` below as graph entry-points instead.
  "script": {
    // The absolute path to the script
    "path": "/workspace/script.py",
    // The id of the script's node in the `resolution` map below
    "id": "script+/workspace/script.py"
  },
  // Information about the workspace target, omitted when `--script` is used.
  "workspace": {
    // The absolute path to the workspace root
    "path": "/workspace",
    // The id of the workspace's node in the `resolution` map below
    "id": "workspace+/workspace"
  },
  // Any requirements on the python version this workspace has
  //
  // `marker` fields all have this as an implicit constraint that is omitted for cleanliness
  "requires_python": ">=3.12",
  // Module owners refer to entries in `environment.packages`.
  // Matched package IDs also refer to nodes in `resolution`.
  "modules": {
    "idna": {
      "owners": [
        {
          "package_id": "idna==3.10@unmanaged+/workspace/.venv/lib/python3.12/site-packages/idna-3.10.dist-info"
        }
      ]
    }
  },
  // A list of workspace members
  "members": [
    {
      // The name of the package
      "name": "mypackage",
      // The directory that contains its pyproject.toml
      "path": "/workspace/packages/mypackage",
      // The id of this package's info in the `resolution` map below
      "id": "mypackage==0.1.0@editable+/workspace/packages/mypackage"
    },
  ],
  // A list-of-sets of workspace items that are mutually-exclusive to install,
  // presumably because they need to install different versions of the same package.
  //
  // Any attempt to install two things that belong to the same set must be rejected.
  //
  // There are 3 kinds of item:
  //
  // * Project -- "kind": "project"
  // * Extra   -- "kind": { "extra": "extraname" }
  // * Group   -- "kind": { "group": "groupname" }
  "conflicts": {
    "sets": [
      {
        "items": [
          {
            "package": "mypackage",
            "kind": { "extra": "myextra" }
            "id": "mypackage[myextra]==0.1.0@editable+/workspace/packages/mypackage",
          }
          {
            "package": "mypackage",
            "kind": { "group": "mygroup" }
            "id": "mypackage:mygroup==0.1.0@editable+/workspace/packages/mypackage",
          }
        ]
      }
    ]
  }
  // Resolved information about packages and dependencies.
  //
  // Each entry in this map is a node in the dependency graph. There are currently
  // 5 kinds of node in the dependency graph, although more are planned in the future.
  //
  // * Scripts  -- "kind": "script"
  // * Workspaces -- "kind": "workspace"
  // * Packages -- "kind": "package"
  // * Extras   -- "kind": { "extra": "extraname" }
  // * Groups   -- "kind": { "group": "groupname" }
  //
  // Package nodes contain most of the metadata, while other nodes are mostly just a list
  // of dependencies. The different kinds of node are included like this to encourage correct
  // analysis of the graph. For instance, a node for `mypackage[someextra]` always depends on
  // `mypackage`, while `mypackage:somegroup` does not (because dependency-groups are just a
  // list of packages you might want to install while working on `mypackage`). Sugars like
  // `mypackage[extra1, extra2]` are decomposed into separate dependencies on `mypackage[extra1]`
  // and `mypackage[extra2]`.
  //
  // The ids used here are human-readable but should be handled as opaque (the nodes contain
  // the same information in a more convenient form).
  "resolution": {

    // The script node is present when metadata was requested with `--script`. Its dependencies
    // are the direct requirements declared by the script.
    "script+/workspace/script.py": {
      "kind": "script",
      "path": "/workspace/script.py",
      "dependencies": [
        {
          "id": "iniconfig==2.0.0@registry+https://pypi.org/simple"
        }
      ]
    },

    // The workspace node owns metadata defined directly on the workspace root.
    "workspace+/workspace": {
      "kind": "workspace",
      "path": "/workspace",
      "dependencies": [],
      "dependency_groups": [
        {
          "name": "dev",
          "id": "workspace+/workspace:dev"
        }
      ]
    },

    // This node is a dependency group defined on the non-package workspace root.
    "workspace+/workspace:dev": {
      "kind": { "group": "dev" },
      "path": "/workspace",
      "dependencies": [
        {
          "id": "iniconfig==2.0.0@registry+https://pypi.org/simple"
        }
      ]
    },

    // This node is a workspace member
    "mypackage==0.1.0@editable+/workspace/packages/mypackage": {
      // The name of the package
      "name": "mypackage",
      // The version of the package (this may be missing, as source trees do not need versions)
      "version": "0.1.0",
      // The source of the package, in this case it's an editable whose path relative to the
      // `workspace_root` is `./packages/mypackage`
      "source": {
        "editable": "/workspace/packages/mypackage"
      },
      // The kind of the node, in this case "package" (see the docs on `resolution` above for details)
      "kind": "package",
      // The dependencies that must be installed to also install this node into an environment
      "dependencies": [
        {
          // The id of the node to lookup for details
          "id": "iniconfig==2.0.0@registry+https://pypi.org/simple"
          "marker": "marker": "sys_platform == 'linux'"
        }
      ],
      // The extras that this package defines
      "optional_dependencies": [
        {
          "name": "myextra",
          "id": "mypackage[myextra]==0.1.0@editable+/workspace/packages/mypackage"
        }
      ],
      // The dependency groups this package defines
      "dependency_groups": [
        {
          "name": "mygroup",
          "id": "mypackage:mygroup==0.1.0@editable+/workspace/packages/mypackage"
        }
      ]
    },

    // This node is an extra on a workspace member
    "mypackage[myextra]==0.1.0@editable+/workspace/packages/mypackage": {
      // These fields will match the package node above
      "name": "mypackage",
      "version": "0.1.0",
      "source": {
        "editable": "/workspace/packages/mypackage"
      },
      // But these two will differ from the package node above
      "kind": { "extra": "myextra" },
      "dependencies": [
        {
          "id": "mypackage==0.1.0@editable+/workspace/packages/mypackage"
        }
        {
          "id": "anyio==2.0.0@registry+https://pypi.org/simple"
        }
      ]
    },

    // This node is a dependency-group on a workspace member
    "mypackage:mygroup==0.1.0@editable+/workspace/packages/mypackage": {
      // These fields will match the package node above
      "name": "mypackage",
      "version": "0.1.0",
      "source": {
        "editable": "/workspace/packages/mypackage"
      },
      // But these two will differ from the package node above
      "kind": { "extra": "myextra" },
      "dependencies": [
        {
          "id": "anyio==1.0.0@registry+https://pypi.org/simple"
        }
      ]
    },

    // This node is a package on pypi
    "iniconfig==2.0.0@registry+https://pypi.org/simple": {
      "name": "iniconfig",
      "version": "2.0.0",
      // registry sources look like this
      "source": {
        "registry": {
          "url": "https://pypi.org/simple"
        }
      },
      "kind": "package",
      "dependencies": [],
      // Details on the package's source distribution
      "sdist": {
        // May alternatively be `path`
        "url": "https://files.pythonhosted.org/packages/d7/4b/cbd8e699e64a6f16ca3a8220661b5f83792b3017d0f79807cb8708d33913/iniconfig-2.0.0.tar.gz",
        "hashes": {
          "sha256": "2d91e135bf72d31a410b17c16da610a82cb55f6b0477d1a902134b24a455b8b3"
        },
        "size": 4646,
        "upload_time": "2023-01-07T11:08:11.254Z"
      },
      // The wheels we found for this package
      "wheels": [
        {
          // May alternatively be `path`
          "url": "https://files.pythonhosted.org/packages/ef/a6/62565a6e1cf69e10f5727360368e451d4b7f58beeac6173dc9db836a5b46/iniconfig-2.0.0-py3-none-any.whl",
          "hashes": {
            "sha256": "b6a85871a79d2e3b22d2d1b94ac2824226a63c6b741c88f7ae975f18b6778374"
          },
          "size": 5892,
          "upload_time": "2023-01-07T11:08:09.864Z",
          // Parsing this name is how you know what platform a wheel supports
          "filename": "iniconfig-2.0.0-py3-none-any.whl"
        }
      ]
    }

    // ...and so on
    "anyio==1.0.0@registry+https://pypi.org/simple": { ... }
    "anyio==2.0.0@registry+https://pypi.org/simple": { ... }
  }
}
```
