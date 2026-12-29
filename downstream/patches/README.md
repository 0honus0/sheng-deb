# 补丁目录

每个组件的路径由 [versions.toml](../versions.toml) 指定。`series` 只列当前组件的补丁文件名，按先后顺序应用。补丁说明记录目标版本、上游问题和验证方法。

只有显式调用 [prepare-source.py](../scripts/prepare-source.py) 才会应用补丁。目录结构和用法见[维护说明](../README.md)。
