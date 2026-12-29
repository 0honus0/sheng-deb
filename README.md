# sheng Debian 增量维护

[变更记录](CHANGELOG.md)

`main` 只维护小米平板 6S Pro（sheng）的构建流程、补丁、工具与测试。上游源码在构建时临时获取。本地工具和 Actions 默认随上游更新，`versions.toml` 记录来源和选取规则。每次记录实际使用的提交，只对该次构建生效。遇到冲突停止构建，核对上游是否已修复后再更新或移除补丁。

| 上游 | 跟随方式 |
| --- | --- |
| [ianchb/debian-sheng](https://github.com/ianchb/debian-sheng) | 默认分支最新提交。Actions 的 `version` 可临时指定其他版本 |
| [ianchb/sm8550-mainline](https://github.com/ianchb/sm8550-mainline) | 读取本次 Debian 上游 `rootfs.yml` 推荐的内核分支，再取该分支最新提交 |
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

## 账户、密码和 SSH

以下是从 [Build sheng Debian](.github/workflows/build.yml) 派发到 [rootfs.yml](.github/workflows/rootfs.yml) 的新镜像默认值。更新内核不会重建账户，也不会改变已安装系统的密码。

| 设置 | [ianchb 上游](https://github.com/ianchb/debian-sheng/blob/HEAD/.github/workflows/rootfs.yml) | 本仓库当前制镜 |
| --- | --- | --- |
| 桌面用户 | `username`，有 sudo 权限 | 默认 `honus`，有 sudo 权限 |
| 密码 | 普通用户和 root 共用 `ROOTFS_PASSWORD`，没设置时回退到公开值 `password` | 同上。未设置时制镜会发出警告并继续 |
| 桌面登录 | 默认自动登录 | 中文 GNOME，GDM 自动登录，默认缩放 200%。锁屏解锁和 sudo 仍可能要求输入密码 |
| SSH | 安装 `openssh-server`，使用 Debian 软件包的默认行为 | 同上。未额外强制启用或禁用服务，也没有自定义 root 登录或密码认证策略 |

Debian 13 的 OpenSSH 软件包在全新安装时通常会启用 `ssh.service`。镜像流程未单独验证启动后的监听状态。部署时使用普通用户，首次联网前设置私有密码。进入系统后可运行以下命令确认实际配置。

```sh
id -un
systemctl is-enabled ssh.service
systemctl is-active ssh.service
sudo sshd -T | grep -E '^(passwordauthentication|permitrootlogin) '
```

旧版构建 52267904738 单独设置了用户 `honus`、密码登录、禁用 root 远程登录并显式启用 SSH。该版本的平板实测可用普通账户登录。现有安装沿用本机密码。仓库的 Actions Secret 无法从 GitHub 页面读回，修改它只影响以后的制镜。`ARTIFACT_PASSWORD` 用于压缩包，和系统登录密码的用途不同。Debian 无需 macOS 安装种子。

引导器和固件交接问题在各自项目处理。

## 桌面和悬浮键盘

默认镜像只安装 GNOME。GJS OSK 是独立的 GNOME Shell 扩展。制镜时从 [GNOME 扩展站](https://extensions.gnome.org/extension/5949/gjs-osk/) 获取与镜像中 Shell 主版本兼容的版本。点顶栏键盘图标开关，点键盘右下角移动图标后拖动，再点一次结束。登录界面和锁屏由系统单独管理。

## 手动构建

在 [Build sheng Debian](https://github.com/0honus0/sheng-deb/actions/workflows/build.yml) 选择维护分支 `main`，点击 Run workflow。

- `version` 留空取上游默认分支，也可以填写该仓库的提交号、分支或标签。实际解析的 Debian 和内核提交写入本次临时分支的 versions.toml 和 build.json。历史 Debian 提交引用的内核分支仍会移动，保留 sheng-build-manifest 以核对实际版本。
- 勾选 `check_only` 会检查源码、补丁、派发和清理流程，跳过制镜。未勾选时生成 Trixie 中文 GNOME 镜像，根分区标签为 debian，使用自编 ARM64 内核。根镜像与固件包加密上传，需要设置 `ARTIFACT_PASSWORD`。系统密码可通过 `ROOTFS_PASSWORD` 设置。若沿用公开默认值，首次联网前请修改普通用户和 root 两个账户的密码。
- 第一个任务准备源码并触发 [Sheng Debian worker](https://github.com/0honus0/sheng-deb/actions/workflows/rootfs.yml)。请在第二个任务查看编译结果和下载产物。成功后清理任务按分支名称和提交号删除本次 build/运行号-尝试号 分支。失败或取消时保留临时分支，便于检查。临时分支公开可见，补丁和源码中不要存放凭据。

临时分支的根目录放上游源码，`.github/` 来自本仓库。维护文件仅在临时分支中放入 `downstream/`，避免两边的 `patches/` 相互覆盖。GitHub 的工作流令牌不能在临时分支发布变更后的工作流。上游制镜步骤变化需要单独审查并移入本仓库的 rootfs.yml。构建清单里的 upstream_workflow 是上游工作流的 Git blob ID，可与已审核版本对照。手动指定版本时只选可信源码。

rootfs 补丁在提交临时分支前应用，kernel 补丁在执行任务拉取内核后应用。用户态软件包当前沿用上游下载流程，userspace、packages 和 overlay 目录不会自动装入镜像。外部软件包和 Debian 软件源仍按构建时的可用版本下载。

## 导出内核和设备树

下载 `debian-esp` 产物，将 `EFI/Debian/Image` 与 `EFI/Debian/sm8550-xiaomi-sheng.dtb` 分别传给 [sheng-boot](https://github.com/0honus0/sheng-boot) 的 `--linux-image` 和 `--dtb`。前者是未压缩的 ARM64 Linux 内核，后者描述平板硬件。把两者打包进引导镜像后，kShimC 可以直接加载 Debian，按分区标签找到根文件系统。只替换 ESP 上的文件不会更新 kShimC 内嵌的内核。

在 Linux 上使用 Bash、dpkg、gzip、coreutils 和 device-tree-compiler。输入是可信的 arm64 内核包，例如原工作流自编内核的 `kernel-custom-deb` 产物。无需安装包或使用 sudo。在仓库根目录运行，第二个参数指定一个尚不存在的本地目录。

```bash
./scripts/export-esp.sh ./linux-xiaomi-sheng.deb ./debian-esp
(cd debian-esp && sha256sum -c SHA256SUMS)
cat debian-esp/kernel-version.txt
```

工具读取同一个包中的 Image.gz、DTB 和模块目录，输出 `EFI/Debian/Image` 与 `EFI/Debian/sm8550-xiaomi-sheng.dtb`。它只写指定的暂存目录，不挂载分区、不改启动菜单。部署前核对目标 Debian 已安装同版本模块。校验和用于检查传输完整性，不能证明硬件可以启动。

运行 `./tests/export-esp.sh` 测试打包和错误输入。导出内核无需重新构建 rootfs。

## 按版本取源码和编译

需要 Git 和 Python 3.11 以上版本。自动读取内核分支还需要 PyYAML（Debian 的 `python3-yaml`）。以下命令在仓库根目录执行。要单次指定分支、标签或提交，可给脚本加 `--ref`，例如 `./scripts/prepare-source.py rootfs --ref master --check`。并行或分步构建时请核对实际采用的上游提交，上游可能在两次调用之间变化。

```bash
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

这组命令编译内核、设备树和模块，未执行安装或生成整机镜像。rootfs 指的是 Debian 构建仓库。完整制镜使用上面的手动入口。

## 新增补丁和升级

1. 在最新上游源码上修改，每项修复单独提交。用 `git format-patch -1 --stdout` 导出到对应目录，按依赖顺序将文件名逐行写入 series。补丁文件放在 series 同级，支持空行及 # 注释。
2. 用 `./scripts/prepare-source.py 组件名 --check` 在临时目录试应用。逐项核对冲突和上游已合入的修复。检查通过后仍需编译、安装测试和硬件回归。
3. 用 `--out 新目录` 保留准备好的源码，工具拒绝覆盖现有目录。补丁用 git apply --index 顺序应用，HEAD 保持上游提交。可用 `git diff --cached` 审阅。若继续开发，先在临时源码中单独提交已暂存的补丁，避免导出新补丁时混入旧改动。
4. 可在 `--` 后追加编译命令。准备失败不会执行命令，编译失败会保留源码供排查。只运行可信来源的构建脚本。
