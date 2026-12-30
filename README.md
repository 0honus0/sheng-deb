# sheng Debian 增量维护

[制镜、桌面与内核更新](dosc/debian.md) · [变更记录](CHANGELOG.md)

`main` 只维护小米平板 6S Pro（sheng）的构建流程、补丁、工具与测试。上游源码在构建时临时获取。本地工具和 Actions 默认随上游更新，`versions.toml` 记录来源和选取规则。每次记录实际使用的提交，只对该次构建生效。遇到冲突停止构建，核对上游是否已修复后再更新或移除补丁。

| 上游 | 跟随方式 |
| --- | --- |
| [ianchb/debian-sheng](https://github.com/ianchb/debian-sheng) | 默认分支最新提交。Actions 的 `version` 可临时指定其他版本 |
| [awsl1414/sm8550-mainline](https://github.com/awsl1414/sm8550-mainline) | 默认分支，使用内核仓库配套的发布脚本和配置。Actions 的 `kernel_ref` 可临时指定分支、标签或提交 |
| [FFT-infra/qualcomm-iris-vaapi](https://github.com/FFT-infra/qualcomm-iris-vaapi) | 在目标 Debian 发行版中按上游打包规则构建高通视频驱动 |
| [ianchb/xiaomi-pen-status](https://github.com/ianchb/xiaomi-pen-status) | 独立工具读取默认分支。整机制镜中的托盘程序仍走原制镜流程 |

Debian 使用分区标签定位根目录，无需 macOS 安装种子。使用 [sheng-boot](https://github.com/0honus0/sheng-boot) 直接引导时，升级内核需同步更新引导内的 Image、DTB 与根分区的内核模块。

| 目录 | 用途 |
| --- | --- |
| packages/ | 按组件存放 Debian 打包源码和构建脚本 |
| patches/rootfs/ | Debian 构建源码补丁 |
| patches/kernel/ | 针对指定内核版本的补丁 |
| patches/userspace/ | 针对用户态组件的补丁 |
| overlay/ | 按目标根目录布局存放独立的设备文件 |
| scripts/ | 独立工具，优先复用现有构建产物 |
| tests/ | 不需要平板的回归测试 |
