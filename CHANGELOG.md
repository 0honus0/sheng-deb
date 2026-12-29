# sheng-deb 相对上游的变更

| 时间（北京时间） | 变更项 | 提交 |
| --- | --- | --- |
| 2026-12-29 08:40 | 默认制镜选用中文 KDE、独立 `debian` 根分区及自编内核，额外导出配套的 `Image` 和 DTB。 | [`f5883e4`](https://github.com/0honus0/sheng-deb/commit/f5883e4771de639cc1db4c8ecb720672b96ad781) |
| 2026-12-29 08:40 | 制镜必须配置 `ROOTFS_PASSWORD`，禁用公开密码回退。根镜像和固件包使用 `ARTIFACT_PASSWORD` 加密。 | [`f5883e4`](https://github.com/0honus0/sheng-deb/commit/f5883e4771de639cc1db4c8ecb720672b96ad781) |
