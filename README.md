<p align="center">
  <img src="https://raw.githubusercontent.com/OpenXRing/.github/main/assets/openxring-mark-full.svg" alt="OpenXRing Logo" width="112" />
</p>

# xring-o1-hub

`OpenXRing` 组织的 **生态总入口、3 机型 x 5 OS 兼容总表、4 列异步看板说明与轻量确定性门禁工具箱**。

> 本仓库不囤积任何操作系统的业务代码，只维护“去哪里找仓库、谁正在做什么、全组织共享的离线校验脚本”，保证各 OS 轨道零摩擦原位自治。

## 快速导航

- **5 轨完整兼容状态矩阵**：[`matrix/compatibility-matrix.md`](matrix/compatibility-matrix.md)
- **机器可读设备与仓库注册表（供 AI 与脚本直读）**：[`matrix/devices.toml`](matrix/devices.toml)
- **4 列异步看板认领流程**：[`board/README.md`](board/README.md)
- **跨 OS 硬件真相库**：[`OpenXRing/xring-o1-docs`](https://github.com/OpenXRing/xring-o1-docs)
- **实时协同 MCP 服务端（Cloudflare Workers + D1/FTS5）**：[`OpenXRing/xring-o1-mcp`](https://github.com/OpenXRing/xring-o1-mcp)（在任意 AI 客户端实时拉取跨轨进展、检索硬件坑点与推送播报）

## 同名仓库消歧提醒

社区中目前存在两对同名独立仓库，请按目标系统与维护者精确区分：

| 仓库 | 目标系统 | 架构形态 | 维护者 |
| :--- | :--- | :--- | :--- |
| [`Lw5959/UniXNU-dijun`](https://github.com/Lw5959/UniXNU-dijun) | **原生 iOS 27.0.1 (`24A446`)** | 单仓全栈自研（`O1Pkg` + XNU + 14 套内核驱动 + `IDB v2`） | `Lw5959` |
| [`ayyy7128/UniXNU-dijun`](https://github.com/ayyy7128/UniXNU-dijun) | **macOS 27.3** | UniXNU Format 2 + `feeds.toml`（共锁 `xring-o1-common` / `NativeMaliMetal`） | `ayyy7128` |
| [`liang1228/UniXNU-violin`](https://github.com/liang1228/UniXNU-violin) | **macOS / iPadOS (UniXNU)** | 独立 `violin` 适配仓（共锁 `xring-o1-common` / `NativeMaliMetal`） | `liang1228` |
| [`ayyy7128/UniXNU-violin`](https://github.com/ayyy7128/UniXNU-violin) | **macOS / iPadOS (UniXNU)** | 独立 `violin` 适配仓（`BSD-2-Clause-Patent`） | `ayyy7128` |

## 轻量确定性门禁工具箱（零第三方依赖，纯 Python 3.11+）

本仓提供 4 个可复制到任意 XRING 仓库的轻量门禁脚本，PR 提交前本地一键运行：

```sh
python3 -B scripts/validate_devices_toml.py matrix/devices.toml
python3 -B scripts/check_agents_budget.py AGENTS.md --max-lines 200 --require-redlines
python3 -B scripts/check_no_blobs.py .
python3 -B -m unittest discover -s tests -v
```

- `scripts/check_no_blobs.py`：拦截闭源固件、IPSW / `.sys` / `.ta` / `reefs.bin` / 私钥与非法大二进制，支持可选 `--allowlist`（或仓根 `.xring-blobs-allowlist`）放行合法测试夹具（私钥扫描始终执行）；
- `scripts/check_dco.py`：校验提交记录均含 `Signed-off-by`（DCO）；
- `scripts/check_agents_budget.py`：检查 `AGENTS.md` 行数预算（默认 `200` 行，支持可选 `--require-redlines` 与 `--warn-only`）；
- `scripts/validate_devices_toml.py`：校验 `matrix/devices.toml` 字段、枚举值、`repo_licenses` 与重复仓名消歧。

### 外部仓库直接复用（Reusable Workflow）

无需复制脚本，在任意仓库工作流中直接调用。默认开启 `check_dco` 与 `check_no_blobs`，**`check_agents_budget` 默认关闭，仅按需开启**：

```yaml
jobs:
  shared-gates:
    uses: OpenXRing/xring-o1-hub/.github/workflows/reusable-xring-gates.yml@main
    with:
      check_agents_budget: false
      agents_path: AGENTS.md
      max_agents_lines: 200
      blob_allowlist: ""
```
