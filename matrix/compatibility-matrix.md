# Xiaomi XRING O1 三机型 x 五系统兼容与实机状态总表

> **状态分级定义**：
> - `hardware-verified`：已在真实 XRING O1 机型上完成同轮启动与实机功能验证；
> - `host-verified`：仅完成主机编译、离线单测或 QEMU 验证，尚未真机复测；
> - `wip`：开发中，未闭环；
> - `reference`：外部社区参考项目索引。

| 操作系统轨 | `dijun` (小米 15S Pro) | `jinghu` (平板 7 Ultra) | `violin` (平板 7S Pro) | 权威公开仓库 |
| :--- | :--- | :--- | :--- | :--- |
| **1. HMOS / OHOS** | `host-verified` (下游实机验证另行维护) | `wip` (配置框架就绪) | `wip` (配置框架就绪) | [`PaeoniaOS-Devices/xiaomi-xring-o1-bsp`](https://github.com/PaeoniaOS-Devices/xiaomi-xring-o1-bsp) / [`xiaomi-xring-o1-kernel`](https://github.com/PaeoniaOS-Devices/xiaomi-xring-o1-kernel) |
| **2. 原生 iOS 27** | `hardware-verified` (Batch 73) | 暂未覆盖 | 暂未覆盖 | [`Lw5959/UniXNU-dijun`](https://github.com/Lw5959/UniXNU-dijun) *(原生 iOS 27.0.1)* |
| **3. macOS / iPadOS** | `hardware-verified` | `hardware-verified` | `hardware-verified` | [`liang1228/UniXNU-violin`](https://github.com/liang1228/UniXNU-violin) / [`ayyy7128/UniXNU-violin`](https://github.com/ayyy7128/UniXNU-violin) / [`ayyy7128/UniXNU-dijun`](https://github.com/ayyy7128/UniXNU-dijun) *(macOS 27.3)* / [`ayyy7128/UniXNU-jinghu`](https://github.com/ayyy7128/UniXNU-jinghu) |
| **4. Windows on ARM64** | `hardware-verified` | `hardware-verified` | `hardware-verified` | [`ayyy7128/Mu-XringO1`](https://github.com/ayyy7128/Mu-XringO1) + [`ayyy7128/O1-WoA-Drivers`](https://github.com/ayyy7128/O1-WoA-Drivers) |
| **5. Linux / Recovery** | `hardware-verified` (7.4 / Rec) | `hardware-verified` (6.18) | `wip` (OrangeFox 实验性) | [`ayyy7128/jinghu-linux`](https://github.com/ayyy7128/jinghu-linux) / [`dijun-linux-7.4`](https://github.com/ayyy7128/dijun-linux-7.4) / [`Lw5959/dijun_orangefox`](https://github.com/Lw5959/dijun_orangefox) / [`liang1228/orangefox-violin-experimental`](https://github.com/liang1228/orangefox-violin-experimental) |

## 共享底层纯硬件种子仓与 XNU 共享底座

- [`Hi-Jiajun/xiaomi-xring-o1-kernel-modules`](https://github.com/Hi-Jiajun/xiaomi-xring-o1-kernel-modules)：Linux 6.18 全源码模块
- [`Hi-Jiajun/xiaomi-xring-o1-user-drivers`](https://github.com/Hi-Jiajun/xiaomi-xring-o1-user-drivers)：用户态外设驱动参考
- [`Hi-Jiajun/xiaomi-dijun-devicetree`](https://github.com/Hi-Jiajun/xiaomi-dijun-devicetree)：纯源码设备树（DTS）
- [`Hi-Jiajun/xiaomi-xring-o1-firmware`](https://github.com/Hi-Jiajun/xiaomi-xring-o1-firmware)：零二进制固件清单与校验工具
- [`Hi-Jiajun/mt6639-wifi7-dijun`](https://github.com/Hi-Jiajun/mt6639-wifi7-dijun)：MT6639 Wi-Fi 7 驱动与 449 项主机单测档案
- [`liang1228/UniXNU-xring-o1-common`](https://github.com/liang1228/UniXNU-xring-o1-common) & [`NativeMaliMetal`](https://github.com/liang1228/NativeMaliMetal)：XNU 侧多机型共享底座与 Mali Metal 栈（`unixnu-shared-core` 轨）
