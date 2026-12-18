# Blind12 R04 matrix snapshots

All 18,684 original matrix-snapshot paths are recoverable. There are 16,124 distinct NPZ byte sequences and 2,560 duplicate paths. This directory covers **matrix** snapshots only, not material-state arrays, solver text traces, or a rebuild of the original split ZIP container.

1. Find the original path in a JSON index. Each row records the original path, byte size, and SHA-256.
2. For a standard index, use its top-level `archive`. For an alias index, use the row's `archive`. Extract the row's `tar_member` from that archive and write it as the original NPZ file. If a row has `repository_path`, use that file from the repository root instead.
3. Compare the restored file's SHA-256 and byte length to the row. The original release checksum list is [one directory up](../ALL_SHA256SUMS_R04.txt).

The hashed filenames inside each tar archive are not the original case paths. Use the index to restore the names and to find files recorded once for multiple paths.
