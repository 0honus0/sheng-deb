# sheng Debian 增量维护

`master` 跟踪 [ianchb/debian-sheng](https://github.com/ianchb/debian-sheng)。`sheng-12gb` 集成平板适配。每项功能单独提交，记录适用版本和验证办法。上游提供等效修复后，先验证再删除对应改动。

| 目录 | 用途 |
| --- | --- |
| packages/ | 按组件存放 Debian 打包源码和构建脚本 |
| patches/kernel/ | 针对指定内核版本的补丁 |
| patches/userspace/ | 针对用户态组件的补丁 |
| overlay/ | 按目标根目录布局存放独立的设备文件 |
| scripts/ | 独立工具，优先复用现有构建产物 |
| tests/ | 不需要平板的回归测试 |

现有上游工作流不会自动应用这些目录。个人账户、自动登录、SSH 和软件包锁定留在部署端。引导器和固件交接问题在各自项目处理。

## 导出内核和设备树

在 Linux 上使用 Bash、dpkg、gzip、coreutils 和 device-tree-compiler。输入是可信的 arm64 内核包，例如原工作流自编内核的 `kernel-custom-deb` 产物。无需安装包或使用 sudo。在仓库根目录运行，第二个参数指定一个尚不存在的本地目录。

```bash
downstream/scripts/export-esp.sh ./linux-xiaomi-sheng.deb ./debian-esp
(cd debian-esp && sha256sum -c SHA256SUMS)
cat debian-esp/kernel-version.txt
```

工具读取同一个包中的 Image.gz、DTB 和模块目录，输出 `EFI/Debian/Image` 与 `EFI/Debian/sm8550-xiaomi-sheng.dtb`。它只写指定的暂存目录，不挂载分区、不改启动菜单。部署前核对目标 Debian 已安装同版本模块。校验和用于检查传输完整性，不能证明硬件可以启动。

运行 `downstream/tests/export-esp.sh` 测试打包和错误输入。上游公开的 rootfs 工作流会直接上传未加密的镜像，导出内核无需重新构建 rootfs。

## 合并上游前

```bash
git fetch origin
git fetch upstream master
git log --oneline origin/master..upstream/master
git diff --stat upstream/master...sheng-12gb
git merge-tree --write-tree sheng-12gb upstream/master
```

最后一条用 Git 2.38 或更新版本预演合并。重点核对内核包路径、模块版本和上游是否已包含同类补丁。先在临时分支合并和运行测试，再更新集成分支。
