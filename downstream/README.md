# sheng Debian 增量维护

本目录可以独立使用。现有 fork 的 `master` 保留作上游对照，`sheng-12gb` 存放本目录。日常更新只需调整 `versions.toml` 和对应补丁。每项功能单独提交，记录适用版本和验证办法。上游提供等效修复后，先验证再删除对应改动。

| 目录 | 用途 |
| --- | --- |
| packages/ | 按组件存放 Debian 打包源码和构建脚本 |
| patches/rootfs/ | Debian 构建源码补丁 |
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

## 按版本取源码和编译

需要 Git 和 Python 3.11 以上版本。以下命令在本目录执行，复制本目录到独立仓库也可使用。每个组件从 versions.toml 读取仓库地址、完整提交号和补丁目录。首次导入的三个 series 留空，方便先验证原版。

```bash
cd downstream
./tests/prepare-source.sh
./scripts/prepare-source.py xiaomi-pen-status --check
```

在 Debian 13 arm64 环境安装构建依赖（build-essential、qt6-base-dev、qt6-svg-dev、qmake6、dpkg-dev）后，可以用发行版的 Qt 编译手写笔托盘程序。上游打包脚本使用当前系统架构，在 x86_64 主机直接运行会得到 amd64 包。

```bash
work=$(mktemp -d)
./scripts/prepare-source.py xiaomi-pen-status --out "$work/pen" -- sh build-deb.sh
```

在具备 ARM64 内核交叉编译依赖的 Linux 主机上，用同一套脚本准备内核与配置。以下例子沿用上游 sm8550.config。编译成功后可在同一目录继续增量编译。

```bash
set -e
work=$(mktemp -d "$HOME/sheng-build.XXXXXXXX")
./scripts/prepare-source.py rootfs --out "$work/debian"
./scripts/prepare-source.py kernel --out "$work/linux"
cp "$work/debian/sm8550.config" "$work/linux/.config"
make -C "$work/linux" ARCH=arm64 LLVM=1 olddefconfig
make -C "$work/linux" ARCH=arm64 LLVM=1 -j"$(nproc)" Image.gz dtbs modules
```

这组命令编译内核、设备树和模块，未执行安装或生成整机镜像。rootfs 指的是 Debian 构建仓库。GitHub 在任务启动前解析工作流，对下载后的 YAML 打补丁不会改变正在运行的任务。完整制镜需在自己的工作流中调用准备工具，再执行构建步骤。上游 rootfs.yml 默认重新克隆内核和下载预编译手写笔包，需要显式改用已准备的源码或产物。

## 新增补丁和升级

1. 在固定版本源码上修改，每项修复单独提交。用 `git format-patch -1 --stdout` 导出到对应目录，按依赖顺序将文件名逐行写入 series。补丁文件放在 series 同级，支持空行及 # 注释。
2. 用 `./scripts/prepare-source.py 组件名 --check` 在临时目录试应用。升级时只改目标组件的 commit，逐项核对冲突和上游已合入的修复。检查通过后仍需编译、安装测试和硬件回归。
3. 用 `--out 新目录` 保留准备好的源码，工具拒绝覆盖现有目录。补丁用 git apply --index 顺序应用，HEAD 保持上游提交。可用 `git diff --cached` 审阅。若继续开发，先在临时源码中单独提交已暂存的补丁，避免导出新补丁时混入旧改动。
4. 可在 `--` 后追加编译命令。准备失败不会执行命令，编译失败会保留源码供排查。只运行可信来源的构建脚本。
