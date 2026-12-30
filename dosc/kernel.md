# 内核补丁与分支对照

[返回首页](../README.md) · [待解决问题](problem.md) · [安装与更新](debian.md)

内核源码来自 [awsl1414/sm8550-mainline](https://github.com/awsl1414/sm8550-mainline)。本仓库主分支只保存内核补丁与[应用顺序](../patches/kernel/series)。构建时拉取上游源码，按顺序应用补丁。补丁文件名前九位对应来源提交，首行保留完整提交号。[变更记录](../CHANGELOG.md) 另列本仓库引入这些改动的提交。

## 已引入的改动

2026-12-30 对照 [sheng 7.4 的源码](https://github.com/awsl1414/sm8550-mainline/tree/6ffa40761be0)。该提交仅供复核，后续构建默认跟随上游。

| 范围 | 解决的问题 | 验证方法与进度 |
| --- | --- | --- |
| Iris 解码 · 2 项 | 允许按解码顺序输出，保留错误缓冲区的时间戳 | [临时内核](https://github.com/0honus0/sheng-deb/actions/runs/52762836828) 上 Chrome 的 AV1 编号样片未倒帧，四种格式共 2,970 帧与软解一致。 |
| 时钟框架与 DSI PLL · 3 项 | 避免不必要地开启父时钟，修复开启失败和 PLL 锁定失败后的清理 | [完整镜像首次启动](https://github.com/0honus0/sheng-deb/actions/runs/52779577577) 的 16 次时钟警告和 8 次 PLL 锁定失败均未复现。刷新率切换和唤醒仍待复测。 |
| SM8550 显示交接 · 1 项 | [Linux 主线修复](https://github.com/torvalds/linux/commit/aa7466a0f1191ebf179c785b62609874110b2a93) 让显示控制器在内核接管前继续访问开机画面 | 完整镜像已进入 GNOME，首次启动无 SMMU 上下文错误。 |
| 外接 DisplayPort · 3 项 | 链路训练失败后清理 PHY 和时钟，启动超时释放像素时钟，重训练后恢复纠错与显示流压缩 | 待测 Type-C 显示器热插拔、重新连接和支持 DSC 的高带宽模式。三项按顺序应用。 |
| WCD938x · 1 项 | 耳机阻抗测量失败时保留原分类，恢复浪涌保护 | 待用走板载编解码器的模拟耳机测试插拔。独立 USB 声卡无法覆盖这条路径。 |
| Iris 编码 · 1 项 | 为 H.264、HEVC 增加去块滤波控制。默认开启，偏移为零 | 参数转换通过 1,014 组模拟测试。实机 `iris-device-check` 可枚举六项控制，尚未实录回放。 |

除显示交接外，上述补丁来自 [GhfunNiHe 的 7.4 分支](https://github.com/GhfunNiHe/sm8550-mainline/tree/sheng-7.4)。[Linux 主线的另一项 DP 修复](https://github.com/torvalds/linux/commit/190629f1cdcd980652030435df917bd394109b1b) 也处理链路启动失败后的重复关闭。当前补丁覆盖更广，还处理变速失败和运行时电源引用，未重复叠加主线改动。

## 其他分支的取舍

| 来源 | 对照结果 |
| --- | --- |
| [ianchb #13](https://github.com/ianchb/sm8550-mainline/pull/13) | 给 MDP 时钟增加 `CLK_OPS_PARENT_ENABLE`。旧版 7.3.4 保留的 13 次启动都报过 `disp_cc_mdss_mdp_clk_src: rcg didn't update its configuration`。两次 7.4 启动均未出现，源码仍保留该警告。若复现再单独试。此项与 DSI PLL 锁定失败分开验证。 |
| [GPU 故障恢复](https://github.com/ianchb/sm8550-mainline/pull/14)、[颜色管理](https://github.com/ianchb/sm8550-mainline/pull/16)、[指纹唤醒](https://github.com/ianchb/sm8550-mainline/pull/17)、[刷新率切换](https://github.com/ianchb/sm8550-mainline/pull/18) | 7.4 已有对应处理，部分实现不同。旧版补丁不重复引入。 |
| [音频](https://github.com/ianchb/sm8550-mainline/pull/25) 与 [休眠](https://github.com/ianchb/sm8550-mainline/pull/11) | 麦克风时钟、TX DAI 和 SoundWire 端口配置已有。7.4 已带多项休眠适配，仍需独立核对唤醒后的 PCIe 警告。 |
| [h4rm00n 相机分支](https://github.com/h4rm00n/sm8550-mainline-sheng/tree/sheng-7.3.6) | IFE、NV12、白平衡和 Firefox、Qt 兼容改动针对 7.3.6。当前已验证前后摄像头出帧，应用兼容性需另测，暂不移植整套相机驱动。 |
| [GNOME 旋转与电源策略](https://github.com/ianchb/debian-sheng/pull/30) | 方案同时改变平板模式、电源键和挂起行为。已有 s2idle 唤醒记录，旋转问题需单独验证。 |

## 切换构建产物

同一上游提交套用不同补丁，可能生成相同的 `uname -r` 和模块目录。配套的 Image、DTB 和模块须取自同一次构建。若目录与运行中的内核同名，先切回另一套已验证内核，再更换闲置模块，避免运行中混用。双系统和三系统打包方式见[更新说明](debian.md)。
