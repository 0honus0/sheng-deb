# sheng-deb 实验分支适配与修复

[主分支的制镜适配](https://github.com/0honus0/sheng-deb/blob/main/CHANGELOG.md)

## [Iris 实验分支](https://github.com/0honus0/sheng-deb/tree/test/iris-frame-order)

[实验内核](https://github.com/0honus0/sheng-deb/actions/runs/52762836828) 已编译并完成离线核对，尚未上机验证。

| 北京时间 | 相对上游的改动 | 本仓库提交 |
| --- | --- | --- |
| 2026-12-30 21:52 | 独立构建 [phxinyang 原仓库](https://github.com/phxinyang/qualcomm-iris-vaapi) 的 ARM64 驱动包，支持单独验证用户态修复。 | [`9c06a7c`](https://github.com/0honus0/sheng-deb/commit/9c06a7c82a43df8dbcb1f10bfcc64e998b0def13) [`3725495`](https://github.com/0honus0/sheng-deb/commit/37254951336e87036c74fab5a7cbb5aa21fbf3a3) |
| 2026-12-30 21:46 | 移植 [SM8550 解码顺序控制](https://github.com/GhfunNiHe/sm8550-mainline/commit/bdb28dbc33c4f0ad5d1c63ffbb85840f10c6e7b8)。允许客户端请求按解码顺序输出，采集队列上限增至 64，供 Iris 驱动同步交付画面。 | [`f0908e9`](https://github.com/0honus0/sheng-deb/commit/f0908e91b12becb3d3bf1f4ea29d7007c498371a) |
| 2026-12-30 21:46 | 移植 [错误缓冲区时间戳修复](https://github.com/GhfunNiHe/sm8550-mainline/commit/10445f65ba342e134d8e70e1a25b3b1a15eed71c)。保留固件返回的时间戳，让用户态驱动能将错误关联到对应输入帧，减少因无法匹配输入帧而发生的同步超时。 | [`f0908e9`](https://github.com/0honus0/sheng-deb/commit/f0908e91b12becb3d3bf1f4ea29d7007c498371a) |
