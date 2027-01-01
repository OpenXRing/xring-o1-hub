# AGENTS.md (xring-o1-hub)

> 本仓库的精简索引地图（预算 `<= 200` 行），仅记录目录职责、验证命令与核心红线。跨系统硬件规范请查阅 `OpenXRing/xring-o1-docs`。

## 1. 仓库定位与目录地图

- `matrix/devices.toml`: 3 机型 (`dijun` / `jinghu` / `violin`) x 5 OS 轨道的机器可读注册表（含 `repo_licenses`）
- `matrix/compatibility-matrix.md`: 人类可读兼容矩阵（与 `devices.toml` 状态保持一致）
- `board/README.md`: 4 列异步看板规则（待认领 -> 进行中 -> 待实机验收 -> 已完成）
- `scripts/`: 零第三方依赖 Python 3.11+ 确定性门禁脚本
- `tests/test_hub_gates.py`: 门禁脚本的正向与负向离线单元测试

## 2. 修改后必跑验证命令

改动任何配置、文档或脚本后，提交 PR 前请确保以下命令全部返回退出码 `0`：

```sh
python3 -B scripts/validate_devices_toml.py matrix/devices.toml
python3 -B scripts/check_agents_budget.py AGENTS.md --max-lines 200 --require-redlines
python3 -B scripts/check_no_blobs.py .
python3 -B -m unittest discover -s tests -v
```

## 3. 安全、合规与证据红线

1. **严禁提交闭源与隐私内容**：禁止入库 IPSW / DMG / `.sys` / 原厂 `.bin/.fw/.ta` / `reefs.bin` / 私钥 / 个人三码或私有仓库内部链接。
2. **证据级别诚实标注**：`devices.toml` 与矩阵仅使用 `hardware-verified`、`host-verified`、`wip`、`reference` 四种状态；主机或容器校验通过不得标为 `hardware-verified`。
3. **同名仓库消歧**：涉及 `UniXNU-dijun` 或 `UniXNU-violin` 时须同时写明维护者与目标系统。
4. **DCO 与简洁 PR 说明**：全部 commit 带 `git commit -s`；PR 说明按模板简洁概括范围、验证与风险。
