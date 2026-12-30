# sheng-deb 当前适配与修复

| 北京时间 | 相对上游的改动 | 本仓库提交 |
| --- | --- | --- |
| 2026-12-30 23:03 | 回移 [Linux 主线 SM8550 MDSS 交接修复](https://github.com/torvalds/linux/commit/aa7466a0f1191ebf179c785b62609874110b2a93)，针对显示驱动接管前读取开机画面触发的 SMMU 地址转换错误。 | [`a7330d7`](https://github.com/0honus0/sheng-deb/commit/a7330d74caf5f27043d10eec0efe70ed8eb57cde) |
| 2026-12-30 23:03 | 手写笔状态工具改用目标发行版的 Qt 6 编译并随镜像安装，提供独立 `pen` 构建入口，解决预编译包要求 Qt 6.10 导致 Debian 13 无法启动的问题。 | [`a16fa9f`](https://github.com/0honus0/sheng-deb/commit/a16fa9f887baac7f0c6d9a0e448ecc3c9f7610c5) |
| 2026-12-30 22:58 | 移植 [清理未用时钟](https://github.com/GhfunNiHe/sm8550-mainline/commit/efdd5446f8482af88f186fb6adccaf904c8b79ef) 和 [补齐时钟父子关系](https://github.com/GhfunNiHe/sm8550-mainline/commit/5467b8f567cfb71c62ef4b5635b41f9c884d45d1) 两项修复。避免启动时提前开启尚未就绪的父时钟，启用失败时只释放已取得的引用。 | [`877e00e`](https://github.com/0honus0/sheng-deb/commit/877e00ee27415c6f62ff83541b4285d3a78a8d71) |
| 2026-12-30 22:58 | 移植 [DSI PLL 失败清理](https://github.com/GhfunNiHe/sm8550-mainline/commit/735f50e6e6d953400977558e03cd901709846d50)。锁定失败时清除控制位，释放主从 PLL 的偏置引用，避免影响后续重试。 | [`877e00e`](https://github.com/0honus0/sheng-deb/commit/877e00ee27415c6f62ff83541b4285d3a78a8d71) |
| 2026-12-30 22:42 | 主分支构建默认应用下列两项 Iris 内核补丁。制镜入口可单独编译内核及配套设备树，或仅构建 Iris 用户态驱动。 | [`7423955`](https://github.com/0honus0/sheng-deb/commit/74239551e784ca2b75d112ea84f2a45d2ae3171b) |
| 2026-12-30 21:55 | 制镜时改从 [phxinyang 原仓库](https://github.com/phxinyang/qualcomm-iris-vaapi) 获取 Iris VA-API 驱动，按其 Debian 规则构建 ARM64 包。 | [`d826fa6`](https://github.com/0honus0/sheng-deb/commit/d826fa6cf776f9ee0ebc9a23dd89cf16489b814d) |
| 2026-12-30 21:46 | 移植 [SM8550 解码顺序控制](https://github.com/GhfunNiHe/sm8550-mainline/commit/bdb28dbc33c4f0ad5d1c63ffbb85840f10c6e7b8)。允许客户端请求按解码顺序输出，采集队列上限增至 64，供 Iris 驱动同步交付画面。 | [`f0908e9`](https://github.com/0honus0/sheng-deb/commit/f0908e91b12becb3d3bf1f4ea29d7007c498371a) |
| 2026-12-30 21:46 | 移植 [错误缓冲区时间戳修复](https://github.com/GhfunNiHe/sm8550-mainline/commit/10445f65ba342e134d8e70e1a25b3b1a15eed71c)。保留固件返回的时间戳，让用户态驱动能将错误关联到对应输入帧，减少因无法匹配输入帧而发生的同步超时。 | [`f0908e9`](https://github.com/0honus0/sheng-deb/commit/f0908e91b12becb3d3bf1f4ea29d7007c498371a) |
| 2026-12-30 21:23 | 从同一内核包生成独立的 `boot.img`，并导出 `Image` 和 DTB，供 [sheng-boot](https://github.com/0honus0/sheng-boot) 组装三系统引导。kShimC 可直接启动 Debian。 | [`3089657`](https://github.com/0honus0/sheng-deb/commit/3089657155ff99d2602cec24c69f61b075be30df) |
| 2026-12-30 21:21 | 接入 awsl1414 的内核发布脚本和配套配置，增加 `kernel_ref` 手填入口。制镜时编译并预装 Iris VA-API 驱动。 | [`267e99a`](https://github.com/0honus0/sheng-deb/commit/267e99a19160c2f4823a2e6980878051cba2c6f7) |
| 2026-12-30 21:21 | GNOME 镜像补齐 `libpam-fprintd`，让 GDM 能用已录入的指纹解锁。加入 GNOME 相机及 libcamera、PipeWire、GStreamer 相机组件。 | [`267e99a`](https://github.com/0honus0/sheng-deb/commit/267e99a19160c2f4823a2e6980878051cba2c6f7) |
| 2026-12-30 20:17 | 为所选 Debian 发行版增加安全更新源和常规更新源，在安装基础包前启用 HTTPS 证书。 | [`0c15549`](https://github.com/0honus0/sheng-deb/commit/0c15549b57bdf69023b65d33c245ec018985c15b) |
| 2026-12-29 21:16 | 独立回移 [Mutter !4914](https://gitlab.gnome.org/GNOME/mutter/-/merge_requests/4914)，修复从快捷面板打开设置后首次触摸误落到后台窗口的问题。单独选装，Debian 源码已含修复时跳过。 | [`7ff2de7`](https://github.com/0honus0/sheng-deb/commit/7ff2de76aa1ad8457bd48b7bdf07a979f8f1772f) |
| 2026-12-29 19:09 | 默认安装中文 GNOME 单桌面，GDM 自动登录 `honus`，缩放 200%。按 GNOME Shell 版本安装兼容的 GJS OSK，支持图标开关和拖动。 | [`764570c`](https://github.com/0honus0/sheng-deb/commit/764570c1a6965c9c3a6eee1ff2ccdc1029b26d30) [`006f9f4`](https://github.com/0honus0/sheng-deb/commit/006f9f4ad4716a907ec39ae4ac93004a5b8b5f73) |
| 2026-12-29 18:40 | 原版 qbootctl 标记当前槽前等待 `boot_a`、`boot_b` 分区链接和 udev 事件就绪，完成后只读复核成功标志，避免分区重扫时链接暂时缺失。 | [`62617b5`](https://github.com/0honus0/sheng-deb/commit/62617b5de38594009f03a25890ba1f4ac78da536) |
| 2026-12-29 08:40 | 默认使用独立的 `debian` 根分区。用 `ARTIFACT_PASSWORD` 加密根镜像和固件包。 | [`f5883e4`](https://github.com/0honus0/sheng-deb/commit/f5883e4771de639cc1db4c8ecb720672b96ad781) |
