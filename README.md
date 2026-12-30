# sheng Debian · Iris 视频倒帧实验

[主分支与整机制镜](https://github.com/0honus0/sheng-deb/tree/main) · [本分支的适配与修复](CHANGELOG.md)

`test/iris-frame-order` 单独构建内核和 Iris 用户态驱动。实验目标是复测 AV1 参考帧复用、H.264 拖动和片尾显示旧帧的问题。

## 当前上游

| 组件 | 来源 | 本分支用法 |
| --- | --- | --- |
| 内核与设备树 | [awsl1414/sm8550-mainline](https://github.com/awsl1414/sm8550-mainline) | 使用配套发布脚本和配置，`kernel_ref` 留空跟随默认分支。 |
| Iris 内核补丁 | [GhfunNiHe/sm8550-mainline](https://github.com/GhfunNiHe/sm8550-mainline) | 只移植[补丁列表](patches/kernel/series)中的解码顺序控制与错误时间戳处理。 |
| Iris 用户态驱动 | [phxinyang/qualcomm-iris-vaapi](https://github.com/phxinyang/qualcomm-iris-vaapi) | 跟随默认分支，用上游 Debian 规则构建 ARM64 包。 |

## 构建与验证

手动运行 [rootfs.yml](.github/workflows/rootfs.yml) 时选择本分支。默认生成 `kernel-custom-deb`、`debian-esp` 和 `iris-deb`，勾选 `driver_only` 可只编译驱动。三系统引导使用同批 Image、DTB 和内核模块。

验证时分别测试默认设置和 `V4L2_VA_AV1_FORCE_SHOWN=1`。按画面帧号核对顺序，Chrome 的丢帧计数无法识别闪回旧画面。主分支已记录[未打内核补丁时的实测结果](https://github.com/0honus0/sheng-deb/blob/main/README.md#74-实机验证)。
