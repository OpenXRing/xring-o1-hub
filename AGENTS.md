# AGENTS.md (xring-o1-hub)

> 手写精简“地图式”上下文（严控 <= 120 行）。只放入口、验证命令与不可触碰的硬红线；详细硬件规范请前往 `OpenXRing/xring-o1-docs`。

## 1. 仓库定位与目录地图

- `matrix/devices.toml`: 3 机型 (`dijun` / `jinghu` / `violin`) x 5 OS 轨道的机器可读权威注册表
- `matrix/compatibility-matrix.md`: 人类可读兼容矩阵（必须与 `devices.toml` 状态一致）
- `board/README.md`: 4 列异步看板规则（待认领 -> 进行中 -> 待实机验收 -> 已完成）
- `scripts/`: 零第三方依赖 Python 3.11+ 确定性门禁脚本
- `tests/test_hub_gates.py`: 门禁脚本的正向与负向离线单元测试

## 2. 修改后必跑验证命令

改动任何配置、文档或脚本后，提交 PR 前必须全部返回退出码 `0`：

```sh
python3 -B scripts/validate_devices_toml.py matrix/devices.toml
python3 -B scripts/check_agents_budget.py AGENTS.md --max-lines 120
python3 -B scripts/check_no_blobs.py .
python3 -B -m unittest discover -s tests -v
```

## 3. 安全、合规与防失真红线

1. **严禁提交闭源与隐私内容**：禁止入库 IPSW / DMG / `.sys` / 原厂 `.bin/.fw/.ta` / `reefs.bin` / 私钥 / 个人三码或私有仓库内部链接。
2. **证据级别严禁虚标**：`devices.toml` 与矩阵中只允许使用 `hardware-verified`、`host-verified`、`wip`、`reference` 四种状态；仅编译通过或 QEMU 跑通不得标为 `hardware-verified`。
3. **强制区分同名仓库**：涉及 `UniXNU-dijun` 时必须同时写明维护者与目标系统（`Lw5959` 原生 iOS 27 vs `ayyy7128` macOS 27.3）。
4. **DCO 与人类 PR 摘要**：全部 commit 带 `git commit -s`；PR 说明按组织默认 5 行模板由人类精简撰写，禁止粘贴 AI 废话墙。
5. **本文件体积预算**：严禁让 AI 自动扩写本文件超过 120 行；新增专题请建独立文档并仅在此补充一行指针。
