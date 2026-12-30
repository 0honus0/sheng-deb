# sheng-deb 相对上游的变更

| 时间（北京时间） | 变更项 | 提交 |
| --- | --- | --- |
| 2026-12-30 21:52 | 实验分支的 Iris 用户态驱动改跟 [phxinyang 主线](https://github.com/phxinyang/qualcomm-iris-vaapi)，验证 Chrome 在拖动和片尾读取旧帧的修复及 AV1 隐藏帧处理。 | [`9c06a7c`](https://github.com/0honus0/sheng-deb/commit/9c06a7c82a43df8dbcb1f10bfcc64e998b0def13) |
| 2026-12-30 21:46 | 实验分支引入 SM8550 Iris 按解码顺序输出和 64 个采集缓冲区（[bdb28dbc3](https://github.com/GhfunNiHe/sm8550-mainline/commit/bdb28dbc33c4f0ad5d1c63ffbb85840f10c6e7b8)），保留错误缓冲区的时间戳（[10445f65b](https://github.com/GhfunNiHe/sm8550-mainline/commit/10445f65ba342e134d8e70e1a25b3b1a15eed71c)）。用于验证 Chrome 倒帧。 | [`f0908e9`](https://github.com/0honus0/sheng-deb/commit/f0908e91b12becb3d3bf1f4ea29d7007c498371a) |
| 2026-12-30 21:23 | 移除旧内核预编译路径。独立 boot 镜像与三系统导出文件使用同一内核包。 | [`3089657`](https://github.com/0honus0/sheng-deb/commit/3089657155ff99d2602cec24c69f61b075be30df) |
| 2026-12-30 21:21 | 改用 awsl1414 的内核发布脚本和配套配置，保留手填引用。制镜加入高通 Iris 视频驱动、GNOME 相机及指纹锁屏认证。 | [`267e99a`](https://github.com/0honus0/sheng-deb/commit/267e99a) |
| 2026-12-30 20:17 | 在主源之外增加所选发行版的 Debian 安全更新源和常规更新源，基础包安装前启用 HTTPS 证书。 | [`0c15549`](https://github.com/0honus0/sheng-deb/commit/0c15549b57bdf69023b65d33c245ec018985c15b) |
| 2026-12-29 21:16 | **临时补丁，独立选装**。回移 [Mutter !4914](https://gitlab.gnome.org/GNOME/mutter/-/merge_requests/4914)，修复[从快捷面板打开设置后首次触摸落到后台窗口](https://gitlab.gnome.org/GNOME/mutter/-/issues/4442)。Debian 源码已包含修复时跳过。官方包实测通过后移除补丁和独立构建。 | [`7ff2de7`](https://github.com/0honus0/sheng-deb/commit/7ff2de76aa1ad8457bd48b7bdf07a979f8f1772f) |
| 2026-12-29 19:09 | 默认制镜改为中文 GNOME 单桌面，GDM 自动登录 `honus`，缩放 200%。预装并启用 GJS OSK，支持顶栏开关和拖动。按镜像中的 Shell 主版本从 GNOME 官方自动获取最新兼容版。 | [`764570c`](https://github.com/0honus0/sheng-deb/commit/764570c1a6965c9c3a6eee1ff2ccdc1029b26d30) [`006f9f4`](https://github.com/0honus0/sheng-deb/commit/006f9f4ad4716a907ec39ae4ac93004a5b8b5f73) |
| 2026-12-29 18:40 | 原版 qbootctl 标记当前槽前等待两条 boot 分区链接和 udev 队列就绪，完成后只读复核实际标志。避免分区重扫时找不到 boot_a。 | [`62617b5`](https://github.com/0honus0/sheng-deb/commit/62617b5de38594009f03a25890ba1f4ac78da536) |
| 2026-12-29 08:40 | 默认使用中文 KDE、独立 `debian` 根分区和自编内核。导出同一内核包的 `Image` 和设备树 DTB，供 sheng-boot 打包，让 kShimC 直接启动 Debian，绕过 macOS UEFI。 | [`f5883e4`](https://github.com/0honus0/sheng-deb/commit/f5883e4771de639cc1db4c8ecb720672b96ad781) |
| 2026-12-29 08:40 | 根镜像和固件包使用 `ARTIFACT_PASSWORD` 加密。 | [`f5883e4`](https://github.com/0honus0/sheng-deb/commit/f5883e4771de639cc1db4c8ecb720672b96ad781) |
