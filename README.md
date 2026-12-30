# 小米平板 6S Pro（sheng）Debian

[制镜、桌面与内核更新](dosc/debian.md) · [待解决问题](dosc/problem.md) · [内核补丁与分支对照](dosc/kernel.md) · [本仓库的适配与修复](CHANGELOG.md)

`main` 默认构建中文 GNOME 镜像，根分区标签为 `debian`。在 [Build sheng Debian](https://github.com/0honus0/sheng-deb/actions/workflows/build.yml) 选择 `target`。默认 `image` 制作完整镜像，`kernel` 只生成内核包和配套 Image、DTB，`iris` 只构建视频驱动包，`pen` 只构建手写笔状态工具。

## 当前上游

| 组件 | 来源 | 采用的内容 |
| --- | --- | --- |
| 制镜 | [ianchb/debian-sheng](https://github.com/ianchb/debian-sheng) | Debian 根文件系统和设备软件包。Actions 的 `version` 可指定分支、标签或提交。 |
| 内核与设备树 | [awsl1414/sm8550-mainline](https://github.com/awsl1414/sm8550-mainline) | 使用配套的 [发布脚本和配置](https://github.com/awsl1414/sm8550-mainline/tree/HEAD/scripts/release)。Actions 的 `kernel_ref` 可单独指定分支、标签或提交。 |
| 视频编解码 | [phxinyang/qualcomm-iris-vaapi](https://github.com/phxinyang/qualcomm-iris-vaapi) | 按原作者的 Debian 打包规则构建 ARM64 用户态驱动，配合内核中的 Qualcomm Iris 驱动。 |
| 设备固件 | [ianchb/sheng-firmware](https://github.com/ianchb/sheng-firmware) | 沿用制镜上游的固件集，包含 CS35L43 扬声器、触控和指纹固件。 |
| 键盘认证 | [ianchb/sheng_devauth](https://github.com/ianchb/sheng_devauth) | 沿用制镜上游的键盘认证服务，复用 qteesupplicant 的 RPMB 监听器。 |
| 手写笔状态 | [ianchb/xiaomi-pen-status](https://github.com/ianchb/xiaomi-pen-status) | 使用默认分支的 `build-deb.sh`，在目标 Debian 发行版的 ARM64 环境内链接该发行版的 Qt 6。 |

[versions.toml](versions.toml) 中的源码默认跟随上游最新提交。制镜与内核的手填引用留空即可。每次构建的 `sheng-build-manifest` 记录本次实际使用的提交。

## 内核和视频驱动

当前采用的 awsl1414 分支在 [map220v 的 SM8550 内核](https://github.com/map220v/sm8550-mainline) 基础上维护 sheng 适配。该分支的 [7.4 设备树](https://github.com/awsl1414/sm8550-mainline/blob/sheng-7.4/arch/arm64/boot/dts/qcom/sm8550-xiaomi-sheng.dts) 默认使用 `s2idle`。该内核还包含主摄驱动和 PCIe 休眠适配。[sheng-boot](https://github.com/0honus0/sheng-boot) 组装时保留设备树的休眠参数。

- **双系统与三系统引导** 使用 [sheng-boot](https://github.com/0honus0/sheng-boot/blob/main/dosc/assembly.md) 组装 kShimC。双系统选 `--dual-boot`，三系统提供 `--uefi`。Image、DTB 和根分区模块取自同一次构建。请勿用单系统 `boot.img` 覆盖多系统菜单。
- **视频驱动**的 [Chrome 旧帧同步修复](https://github.com/phxinyang/qualcomm-iris-vaapi/pull/29) 依赖内核支持按解码顺序输出。[AV1 隐藏帧选项](https://github.com/phxinyang/qualcomm-iris-vaapi/pull/30) 可在应用启动时设置 `V4L2_VA_AV1_FORCE_SHOWN=1`，制镜默认不启用。
- **内核补丁** 按 [series](patches/kernel/series) 顺序应用。从 [GhfunNiHe/sm8550-mainline](https://github.com/GhfunNiHe/sm8550-mainline) 移植 Iris 解码顺序和时间戳修复、H.264 与 HEVC 编码滤波控制、父时钟与 DSI PLL 清理、外接 DisplayPort 故障恢复及 WCD938x 耳机阻抗测量修复。
- **显示交接** 回移 [Linux 主线 SM8550 MDSS 修复](https://github.com/torvalds/linux/commit/aa7466a0f1191ebf179c785b62609874110b2a93)，让显示控制器在内核接管时继续读取开机画面。

### 7.4 实机验证

2026-12-30 使用未加本仓库内核补丁的 7.4 测试。定时和电源键唤醒共 5 次均恢复联网，PCIe 低功耗警告仍在。指纹解锁和前后摄像头连续出帧已验证。

使用 [Iris 用户态驱动](https://github.com/phxinyang/qualcomm-iris-vaapi/commit/5c55bf653b8c4fe6cf104fd027d84c88928856be) 和 Chrome 159 播放同一段 720p60 AV1 编号样片。倒退次数按实际采到的画面编号统计。

| 7.4 内核 | AV1 选项 | 采样帧数 | 画面倒退次数 |
| --- | --- | ---: | ---: |
| 上游原版 | 关闭 | 715 | 258 |
| 上游原版 | 开启 | 718 | 4，均在片尾 |
| [加入两项补丁](https://github.com/0honus0/sheng-deb/actions/runs/52762836828) | 关闭 | 716 | 0 |
| 加入两项补丁 | 开启 | 717 | 0 |

仅带 Iris 补丁的内核通过 Fastboot 临时启动。Chrome 的 H.264 回拖三次和 VP9 连续播放均未出现意外倒退。FFmpeg 硬解 AV1、H.264、VP9 和 HEVC 共 2,970 帧，逐帧像素与软件解码一致。以上测试覆盖本地样片，未验证在线 8K HDR。

2026-12-31 从 [完整镜像 52779577577](https://github.com/0honus0/sheng-deb/actions/runs/52779577577) 配套的双系统常驻引导启动。与仅带两项 Iris 补丁的启动记录相比，DSI PLL 锁定失败从 8 次降为 0，时钟警告从 16 次降为 0，显示 SMMU 上下文错误从 10 次降为 0。Iris 编码滤波控制已可枚举。FPC1553 指纹唤醒实测正常。Wi-Fi 在短时挂起后恢复联网，PCIe L2 超时仍可复现。后续复测见[问题清单](dosc/problem.md)。

## 仓库目录

| 目录 | 用途 |
| --- | --- |
| packages/ | 按组件存放 Debian 打包源码和构建脚本 |
| patches/rootfs/ | Debian 构建源码补丁 |
| patches/kernel/ | 按 series 顺序应用的内核补丁 |
| patches/userspace/ | 针对用户态组件的补丁 |
| overlay/ | 按目标根目录布局存放独立的设备文件 |
| scripts/ | 独立工具，优先复用现有构建产物 |
| tests/ | 不需要平板的回归测试 |
