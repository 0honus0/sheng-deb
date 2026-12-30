# 制镜、桌面与内核更新

[返回仓库首页](../README.md) · [待解决问题](problem.md) · [变更记录](../CHANGELOG.md)

命令从仓库根目录执行。

## 硬件支持

内核和设备树来自 [awsl1414/sm8550-mainline](https://github.com/awsl1414/sm8550-mainline) 的同一构建。工作流使用上游发布脚本生成 Debian 包。双系统和三系统打包均选用 `debian-esp` 中的 Image 和 DTB，保留设备树的 `mem_sleep_default`。请勿直接刷入上游单系统 boot 镜像。

GNOME 镜像随附 GNOME 相机、libcamera、PipeWire 相机插件和 GStreamer 支持。指纹驱动与 fprintd 负责录入，libpam-fprintd 供 GDM 锁屏验证。用户需在本机录入指纹。可用 `wpctl status` 查看摄像头，用 `iris-device-check` 检查视频驱动。Iris 跟随 [phxinyang 原仓库](https://github.com/phxinyang/qualcomm-iris-vaapi) 的默认分支，使用其 Debian 打包规则。Chrome 的[旧帧修复](https://github.com/phxinyang/qualcomm-iris-vaapi/pull/29) 需要内核支持按解码顺序输出。仅凭 `vainfo` 列出支持的格式无法判断播放是否正常。

## 账户、密码和 SSH

以下是从 [Build sheng Debian](../.github/workflows/build.yml) 派发到 [rootfs.yml](../.github/workflows/rootfs.yml) 的新镜像默认值。更新内核不会重建账户，也不会改变已安装系统的密码。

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

[完整镜像 52779577577](https://github.com/0honus0/sheng-deb/actions/runs/52779577577) 实测 SSH 开机启用，普通用户可用密码登录，root 禁止密码登录。修改 `ROOTFS_PASSWORD` 只影响以后的制镜。`ARTIFACT_PASSWORD` 用于压缩包。Debian 无需 macOS 安装种子。

## 桌面和悬浮键盘

默认镜像只安装 GNOME。GJS OSK 是独立的 GNOME Shell 扩展。制镜时从 [GNOME 扩展站](https://extensions.gnome.org/extension/5949/gjs-osk/) 获取与镜像中 Shell 主版本兼容的版本。点顶栏键盘图标开关，点键盘右下角移动图标后拖动，再点一次结束。登录界面和锁屏由系统单独管理。

实机另外启用了 Dash to Panel 底栏、智能拼音和 4 GiB ZRAM，单独安装了 Mutter 触摸修复，并在用户设置中关闭自动亮度和活动热角。底栏布局下，键盘开关随状态区移到底部。以上设置不随镜像强制启用。

## 安装本地 deb 包和日常应用

默认镜像已带 GNOME「相机」(`gnome-snapshot`)。需要用文件管理器双击安装本地软件包时，可在平板上安装 GNOME「软件」和 Debian 插件。以下命令同时安装终端 GPU 监视器 nvtop。

```sh
sudo apt update
sudo apt install gnome-software gnome-software-plugin-deb packagekit xdg-utils nvtop
xdg-mime query default application/vnd.debian.binary-package
```

实机返回 `gnome-software-local-file-packagekit.desktop`。双击可信的 `.deb` 文件会进入安装详情页，再点「安装」并按提示认证。若打开了其他程序，可右键选择「打开方式」里的「软件」。

[VS Code](https://code.visualstudio.com/download) 和 [Google Chrome](https://www.google.com/chrome/) 使用官方 Linux ARM64 的 `.deb` 包。平板架构可用 `dpkg --print-architecture` 查看。实机安装后，微软和 Google 的 ARM64 更新源均可用。上述日常应用按需安装，未加入制镜工作流。

## 手写笔状态

制镜和单独构建都使用目标发行版的 Qt 6 编译原作者源码。已安装的系统可下载 `xiaomi-pen-status-deb`，在下载目录执行 `sudo apt install --reinstall ./xiaomi-pen-status_*_arm64.deb` 覆盖同版本包。GNOME 默认没有传统托盘，可从应用列表打开「手写笔状态」。

## 手动构建

在 [Build sheng Debian](https://github.com/0honus0/sheng-deb/actions/workflows/build.yml) 选择维护分支 `main`，点击 Run workflow。

- `target` 默认为 `image`，生成完整镜像。选择 `kernel` 仅生成 `kernel-custom-deb` 和 `debian-esp`，选择 `iris` 仅生成 `iris-deb`，选择 `pen` 仅生成 `xiaomi-pen-status-deb`。
- `version` 留空取上游默认分支，也可以填写该仓库的提交号、分支或标签。`kernel_ref` 单独选择 awsl1414 内核分支、标签或提交，留空跟随默认分支。Debian、内核和 Iris 的提交只记录在本次临时分支及 sheng-build-manifest 中。
- 勾选 `check_only` 会检查源码、补丁、派发和清理流程，跳过所选目标的构建。完整制镜默认生成 Trixie 中文 GNOME 镜像，根分区标签为 debian，使用自编 ARM64 内核。根镜像与固件包加密上传，需要设置 `ARTIFACT_PASSWORD`。系统密码可通过 `ROOTFS_PASSWORD` 设置。若沿用公开默认值，首次联网前请修改普通用户和 root 两个账户的密码。
- 第一个任务准备源码并触发 [Sheng Debian worker](https://github.com/0honus0/sheng-deb/actions/workflows/rootfs.yml)。请在第二个任务查看编译结果和下载产物。成功后清理任务按分支名称和提交号删除本次 build/运行号-尝试号 分支。失败或取消时保留临时分支，便于检查。临时分支公开可见，补丁和源码中不要存放凭据。

临时分支的根目录放上游源码，`.github/` 来自本仓库。维护文件仅在临时分支中放入 `downstream/`，避免两边的 `patches/` 相互覆盖。GitHub 的工作流令牌不能在临时分支发布变更后的工作流。上游制镜步骤变化需要单独审查并移入本仓库的 rootfs.yml。构建清单里的 upstream_workflow 是上游工作流的 Git blob ID，可与已审核版本对照。手动指定版本时只选可信源码。

rootfs 补丁在提交临时分支前应用，kernel 补丁在执行任务拉取内核后应用。Iris 在目标 Debian 的 ARM64 容器中使用上游 debian/rules 构建。其他设备包继续沿用原制镜流程。外部软件包和 Debian 软件源仍按构建时的可用版本下载。

## 日常软件更新

制镜时保留 Debian 主源，按所选发行版从[更新源模板](../overlay/etc/apt/sources.list.d/sheng-updates.sources.in)生成 `/etc/apt/sources.list.d/sheng-updates.sources`。Debian 13 对应 `trixie-security` 和 `trixie-updates`。测试版的安全支持范围与稳定版不同。制镜流程没有启用自动安装更新，也没有锁定软件包。

```sh
sudo apt update
apt -s upgrade
sudo apt upgrade
```

第一条刷新索引，第二条预览变更，确认后再执行第三条。若清单涉及 `linux-xiaomi-sheng`、固件或声卡适配包，先确认包来源和配套版本。kShimC 内嵌的内核、DTB 和根分区内核模块必须匹配。若用过 Mutter 触控修复，较新的 Debian 官方包可能替换 `+sheng` 版本，升级后复测快捷设置里的首次触摸。

## 导出内核和设备树

下载 `debian-esp` 产物，将 `EFI/Debian/Image` 与 `EFI/Debian/sm8550-xiaomi-sheng.dtb` 分别传给 [sheng-boot](https://github.com/0honus0/sheng-boot/blob/main/dosc/assembly.md) 的 `--linux-image` 和 `--dtb`。HyperOS 与 Debian 双系统使用 `--dual-boot`，需要 macOS 的三系统使用 `--uefi <文件>`。前者无需读取 ESP。两种方式均由 kShimC 直接启动内嵌的 Debian 内核，按分区标签找到根文件系统。只替换 ESP 上的文件不会更新 kShimC 内嵌的内核。

在 Linux 上使用 Bash、dpkg、gzip、coreutils 和 device-tree-compiler。输入是可信的 arm64 内核包，例如工作流导出的 `kernel-custom-deb` 产物。无需安装包或使用 sudo。在仓库根目录运行，第二个参数指定一个尚不存在的本地目录。

```bash
./scripts/export-esp.sh ./linux-xiaomi-sheng.deb ./debian-esp
(cd debian-esp && sha256sum -c SHA256SUMS)
cat debian-esp/kernel-version.txt
```

工具读取同一个包中的 Image.gz、DTB 和模块目录，输出 `EFI/Debian/Image` 与 `EFI/Debian/sm8550-xiaomi-sheng.dtb`。它只写指定的暂存目录，不挂载分区、不改启动菜单。部署前核对目标 Debian 已安装同版本模块。校验和用于检查传输完整性，不能证明硬件可以启动。

运行 `./tests/export-esp.sh` 测试打包和错误输入。导出内核无需重新构建 rootfs。

## 按版本取源码和编译

需要 Git 和 Python 3.11 以上版本。以下命令在仓库根目录执行。要单次指定分支、标签或提交，可给脚本加 `--ref`，例如 `./scripts/prepare-source.py rootfs --ref master --check`。并行或分步构建时请核对实际采用的上游提交，上游可能在两次调用之间变化。

```bash
./tests/prepare-source.sh
./scripts/prepare-source.py xiaomi-pen-status --check
```

在 Debian 13 arm64 环境安装构建依赖（build-essential、qt6-base-dev、qt6-svg-dev、qmake6、dpkg-dev）后，可以用发行版的 Qt 编译手写笔托盘程序。上游打包脚本使用当前系统架构，在 x86_64 主机直接运行会得到 amd64 包。

```bash
work=$(mktemp -d)
./scripts/prepare-source.py xiaomi-pen-status --out "$work/pen" -- sh build-deb.sh
```

在装有 Clang、LLVM、pahole 和内核构建依赖的 Linux 主机上，按 Actions 相同方式调用内核仓库的发布脚本。配置取自同一提交的 `scripts/release/sm8550.config`。

```bash
set -e
work=$(mktemp -d "$HOME/sheng-build.XXXXXXXX")
./scripts/prepare-source.py kernel --out "$work/linux"
bash "$work/linux/scripts/release/build.sh"
./scripts/export-esp.sh "$work/linux/out/linux-xiaomi-sheng.deb" "$work/debian-esp"
```

这组命令编译内核、设备树和模块，未执行安装或生成整机镜像。rootfs 指的是 Debian 构建仓库。完整制镜使用上面的手动入口。

## 新增补丁和升级

1. 在最新上游源码上修改，每项修复单独提交。用 `git format-patch -1 --stdout` 导出到对应目录，按依赖顺序将文件名逐行写入 series。补丁文件放在 series 同级，支持空行及 # 注释。
2. 用 `./scripts/prepare-source.py 组件名 --check` 在临时目录试应用。逐项核对冲突和上游已合入的修复。检查通过后仍需编译、安装测试和硬件回归。
3. 用 `--out 新目录` 保留准备好的源码，工具拒绝覆盖现有目录。补丁用 git apply --index 顺序应用，HEAD 保持上游提交。可用 `git diff --cached` 审阅。若继续开发，先在临时源码中单独提交已暂存的补丁，避免导出新补丁时混入旧改动。
4. 可在 `--` 后追加编译命令。准备失败不会执行命令，编译失败会保留源码供排查。只运行可信来源的构建脚本。
