# 补丁目录

每个组件的路径由 [versions.toml](../versions.toml) 指定。`series` 只列当前组件的补丁文件名，按先后顺序应用。补丁说明记录目标版本、上游问题和验证方法。

Actions 在创建临时分支时应用 rootfs 补丁，在准备内核时应用 kernel 补丁。用户态组件目前需单独调用 [prepare-source.py](../scripts/prepare-source.py)。目录结构和用法见[维护说明](../README.md)。
