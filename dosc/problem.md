# sheng Debian 待解决问题

[返回首页](../README.md) · [内核补丁与分支对照](kernel.md) · [安装与更新](debian.md)

2026-12-31 复核。实机为小米平板 6S Pro 12 GB，使用 [Debian 13 正式镜像](https://github.com/0honus0/sheng-deb/actions/runs/52779577577)、[kShimC 双系统菜单](https://github.com/0honus0/sheng-boot/actions/runs/52780715800) 和 [awsl1414 的 7.4 内核](https://github.com/awsl1414/sm8550-mainline/tree/6ffa40761be0)，已应用 [11 项补丁](../patches/kernel/series)。以下结论只覆盖这次安装和一次短时挂起。

## 优先复测待机功耗与 Wi-Fi 恢复

指纹唤醒实测正常。一次约 4 秒的 `s2idle` 挂起后，内核计数为成功 1 次、失败 0 次。Wi-Fi 恢复联网，但日志里有两条提示。

```text
qcom-pcie 1c00000.pcie: Timeout waiting for L2 entry! LTSSM: 0x12
hwmon hwmon56: PM: parent phy0 should not be sleeping
```

当时高通低功耗统计 `aosd` 和 `cxsd` 计数均为 0。短时唤醒通过，长时间待机耗电仍待实测。[设备上游 #10](https://github.com/awsl1414/sm8550-mainline/pull/10) 的 D3hot 处理已在当前内核中。[另一款平板的对照实验](https://github.com/xuqianhui1001/lenovo-legion-y700-gen4-tb322fc-elden-linux/commit/4e34c6d67a3b5234c249eae02ec2b9e8ba9fa329) 消除了 L2 超时提示，但仍遇到蓝牙挂起和 Wi-Fi 恢复失败，暂不移植。

下次在断开充电、无线设置一致的条件下，分别记录挂起前后的系统时间、电量、启动 ID 和以下计数。检查实际待机时长、低功耗计数增量、唤醒后联网和蓝牙恢复情况。

```sh
date -Is
cat /proc/sys/kernel/random/boot_id /sys/power/mem_sleep
cat /sys/class/power_supply/*/capacity
grep . /sys/power/suspend_stats/{success,fail}
sudo grep . /sys/kernel/debug/qcom_stats/{aosd,cxsd,apss}
sudo journalctl -k -b -o short-iso -g 'PM: suspend|L2 entry|LTSSM|ath12k|parent phy'
```

## 内核地址随机化未启用

启动日志出现 `KASLR disabled due to lack of seed`。内核已配置 `CONFIG_RANDOMIZE_BASE=y`，早期启动阶段没有获得可用随机种子。稍后的 `random: crng init done` 不会补开本次启动的 KASLR。

后续在 [sheng-boot](https://github.com/0honus0/sheng-boot) 核对启动时设备树交接，参考 [Linux arm64 早期初始化](https://github.com/awsl1414/sm8550-mainline/blob/6ffa40761be0/arch/arm64/kernel/pi/kaslr_early.c) 和 [U-Boot 的启动时种子支持](https://github.com/u-boot/u-boot/blob/master/cmd/kaslrseed.c)。未找到已验证的同机 kShimC 修复。种子应在每次启动时重新生成，不能把固定值写进镜像。

## 传感器服务启动日志

`adsprpcd` 的 29 条错误级别日志集中在开机后约 2.6 至 3.7 秒，涉及 `/odm/etc/sensors/config` 等安卓路径和 DSP 调用。复核时 `adsprpcd-sensorspd`、`iio-sensor-proxy` 均在运行，系统能枚举加速度计与环境光传感器。尚未验证全部读数和旋转行为。

[制镜上游 PR #31](https://github.com/ianchb/debian-sheng/pull/31) 提议改用发行版的 FastRPC 和 libssc 软件包。当前 Trixie 软件源未提供所需的 `fastrpc-support`、`libssc2`、`libssc-bin` 和 `libssc-dev`。等软件包可用后，再比较启动日志、旋转和唤醒后的传感器读数。暂不混用其他 Debian 发行版的软件源。

## GNOME 自动登录与钥匙环

GDM 自动登录时出现 `gkr-pam: couldn't unlock the login keyring`。本次新装只有会话钥匙环，尚未创建持久登录钥匙环。自动登录没有密码可供 [GNOME Keyring PAM 模块](https://wiki.gnome.org/Projects/GnomeKeyring/Pam) 解锁。指纹解锁屏幕也不会提供登录密码。

目前保留自动登录。若日常应用反复要求解锁，再对照手动密码登录与自动登录，确认应用能否在下次登录后读取已保存的凭据。未修改钥匙环密码或 PAM 策略。

## 其他启动警告

日志有 `CPU features: Unsupported CPU feature variation detected`，涉及部分 CPU 核心的特性寄存器差异。8 个核心均在线。另有 PCIe PERST# 设备树提示、部分设备使用替代电源调节器，以及显示时序 `low vbp+vfp` 警告。后续升级内核时对照日志，并在切换刷新率时观察画面。当前未确认这些提示导致了具体功能故障。
