# sheng-deb 变更记录

| 时间（北京时间） | 变更项 | 提交 |
| --- | --- | --- |
| 2026-12-29 11:43 | 说明上游、新制镜与旧版安装的账户、密码及 SSH 差异。 | [`7e703ba`](https://github.com/0honus0/sheng-deb/commit/7e703baa1f43c750abb45074824b8f631ddf4feb) |
| 2026-12-29 11:32 | 本地工具与 Actions 跟随 Debian 上游默认分支，按上游推荐分支取内核。支持单次指定来源。 | [`33f924d`](https://github.com/0honus0/sheng-deb/commit/33f924db30496d4428ac10ad16756b1ac692277a) |
| 2026-12-29 08:55 | 说明 main 与临时构建分支各自应用的补丁。 | [`87a48e2`](https://github.com/0honus0/sheng-deb/commit/87a48e21b90cc9b7c72f91413fe4fbeb9d7bb837) |
| 2026-12-29 08:54 | main 只保留维护文件，构建时临时取上游源码。 | [`e2e0a26`](https://github.com/0honus0/sheng-deb/commit/e2e0a26b993c61577a2a2504042460d9c09d6a87) |
| 2026-12-29 08:43 | 执行任务成功后按分支名和提交号清理当次临时分支。 | [`67adf5d`](https://github.com/0honus0/sheng-deb/commit/67adf5d6fc665256918638cda71402d3b6e8f3f0) |
| 2026-12-29 08:40 | 单独派发构建，记录实际 Debian 与内核提交。制镜要求 `ROOTFS_PASSWORD`，无公开密码回退。用户名沿用上游 `username`。 | [`f5883e4`](https://github.com/0honus0/sheng-deb/commit/f5883e4771de639cc1db4c8ecb720672b96ad781) |
| 2026-12-29 08:31 | 增加分组件取源码和顺序应用补丁的工具，后由 `33f924d` 调整默认取版方式。 | [`82e7d3b`](https://github.com/0honus0/sheng-deb/commit/82e7d3b1d8775416a86f2b3f820c2902577b473d) |
| 2026-12-29 08:09 | 从同一 Debian 内核包导出并校验 Image、DTB 与模块版本。 | [`adc4b48`](https://github.com/0honus0/sheng-deb/commit/adc4b48d1a28784a629fa75245097b776250cdbf) |
| 2026-12-29 08:09 | 拆分维护补丁、设备文件和打包目录。 | [`14cca99`](https://github.com/0honus0/sheng-deb/commit/14cca99782054fa5cd2090efd3b29c1ff7d5c2bd) |
| 2026-12-29 08:03 | 回退下列五项旧版定制，恢复上游制镜流程。已安装系统不受影响。 | [`e710766`](https://github.com/0honus0/sheng-deb/commit/e710766882d5cd5876f3d774dd13378c2d8cd00c) |
| 2026-12-28 17:38 | 旧版检测 7-Zip、锁定设备内核并检查安全更新，已回退。 | [`84bc16f`](https://github.com/0honus0/sheng-deb/commit/84bc16f325144f06d0a473953857dc7656539dee) |
| 2026-12-28 17:03 | 旧版用户名改为 `honus` 并校验 sudo 权限，已回退。 | [`35a363c`](https://github.com/0honus0/sheng-deb/commit/35a363cf1327f45cc8422bc244f318216dca692a) |
| 2026-12-28 17:01 | 旧版显式启用 KDE 自动登录和普通用户 SSH 密码登录，禁止 root 远程登录，已回退。 | [`6cdac99`](https://github.com/0honus0/sheng-deb/commit/6cdac999295b592a0a631e256340801897c9e3d6) |
| 2026-12-28 16:58 | 旧版更换 libssc 与 iio-sensor-proxy 源码包来源，已回退。 | [`9cba772`](https://github.com/0honus0/sheng-deb/commit/9cba772a000504b3071ab40ebb09157abff53d3f) |
| 2026-12-28 16:52 | 旧版增加 EFI 文件导出和根镜像保护，已回退。 | [`8a16f53`](https://github.com/0honus0/sheng-deb/commit/8a16f534f5c4317ece51f8c4cc7c8c91d4cde8fe) |
