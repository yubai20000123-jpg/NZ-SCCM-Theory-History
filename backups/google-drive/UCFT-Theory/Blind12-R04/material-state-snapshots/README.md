# Blind12 R04 材料状态快照

本目录分批保存 R04 的原始材料状态 NPZ，**不是完整清单**。每个 `.tar.xz` 配有同名 JSON 索引。索引将原始路径映射到归档中的文件，并提供原文件的字节数和 SHA-256。算例、加载分支及装配点编号以原始路径为准。

## 恢复单个文件

1. 在 JSON 中搜索 `original_path`，找到对应的 `tar_member`。
2. 下载同名 `.tar.xz`，用标准工具提取该条目，例如 `tar -xJf <archive.tar.xz> <tar_member>`。
3. 对提取的 NPZ 运行 `sha256sum <tar_member>`，与索引中的 `sha256` 比对。需要按原始目录恢复时，将已核验文件复制到 `original_path`。
4. 若条目列在别名索引中，按其 `archive` 和 `tar_member` 提取即可；相同内容只保存一份。

这些数据为原始数值快照，解包不需要重跑模型。读取 NPZ 可用 NumPy 的 `numpy.load(path, allow_pickle=False)`。矩阵快照在[独立目录](../matrix-snapshots/)。
