# GNOME 快捷面板触摸修复

在 Wayland 下将浏览器最大化，用触屏从右上角快捷面板点齿轮。设置出现后，第一次点设置侧栏或滚动，事件可能落到后面的浏览器。见 [Mutter #4442](https://gitlab.gnome.org/GNOME/mutter/-/issues/4442)。

[上游 !4914](https://gitlab.gnome.org/GNOME/mutter/-/merge_requests/4914) 在触摸离开且未送达开始事件时清除旧目标。GNOME 48.8 已带此修复。实机 Debian 13 的 48.7-0+deb13u1 尚未包含该改动。

[独立工作流](../../.github/workflows/mutter.yml) 使用 Debian 13 的当前源码和打包规则。已包含修复时跳过，补丁不适用时停止。常规制镜不调用该工作流。

产物中 `patched/` 和 `original/` 分别存放修改版和发行版的四个运行时包。仅安装其中一整组。先在平板运行 `apt-get -s install ./patched/*.deb` 确认升级范围。回退前同样模拟 `apt-get -s install --allow-downgrades ./original/*.deb`。实际更换后需退出桌面再登录。

验证时分别在设置关闭、设置已打开并位于后台两种情况下复现上述操作。每次第一次触摸都应由设置窗口接收。待 Debian 官方包包含修复并在平板通过同一测试，移除本目录和独立工作流，保留变更记录。
