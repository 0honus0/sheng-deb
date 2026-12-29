# sheng-deb 相对上游的变更

| 时间（北京时间） | 变更项 | 提交 |
| --- | --- | --- |
| 2026-12-29 08:40 | 默认使用中文 KDE、独立 `debian` 根分区和自编内核。导出同一内核包的 `Image` 和设备树 DTB，供 sheng-boot 打包，让 kShimC 直接启动 Debian，绕过 macOS UEFI。 | [`f5883e4`](https://github.com/0honus0/sheng-deb/commit/f5883e4771de639cc1db4c8ecb720672b96ad781) |
| 2026-12-29 08:40 | 根镜像和固件包使用 `ARTIFACT_PASSWORD` 加密。 | [`f5883e4`](https://github.com/0honus0/sheng-deb/commit/f5883e4771de639cc1db4c8ecb720672b96ad781) |
