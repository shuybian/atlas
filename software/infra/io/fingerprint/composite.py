from __future__ import annotations

import hashlib
import json
import stat
from pathlib import Path

from .engine import hash_file
from .strategies import SpanStrategy, select_indices
from .walk import DirEntry, walk_dir


def hash_path(
    path: str | Path,
    file_strategy: SpanStrategy,
    *,
    file_prefix: str,
    dir_prefix: str,
    file_header: str | None,
    dir_file_limit: int | None,
    prewalked: list[DirEntry] | None = None,
) -> str:
    """统一入口：普通文件直达 Engine，目录遍历后逐项复用同一个 Engine。"""
    p = Path(path)
    st = p.stat()  # 允许顶层资产软链接；不存在或断链直接抛 FileNotFoundError
    if stat.S_ISDIR(st.st_mode):
        entries = walk_dir(p) if prewalked is None else prewalked
        digest = _hash_dir(
            entries,
            file_strategy,
            file_header=file_header,
            dir_header=dir_prefix,
            dir_file_limit=dir_file_limit,
        )
        return f"{dir_prefix}:{digest}"
    if not stat.S_ISREG(st.st_mode):
        raise ValueError(f"Unsupported path type (expected file or dir): {p}")
    digest = hash_file(p, file_strategy, header=file_header)
    return f"{file_prefix}:{digest}"


def _hash_dir(
    entries: list[DirEntry],
    file_strategy: SpanStrategy,
    *,
    file_header: str | None,
    dir_header: str,
    dir_file_limit: int | None,
) -> str:
    total_size = sum(size for _, _, size in entries)
    hashed_idx = select_indices(len(entries), dir_file_limit)

    h = hashlib.sha256(f"{dir_header}\0{len(entries)}\0{total_size}\0".encode("ascii"))
    for i, (rel, full, size) in enumerate(entries):
        digest = (
            hash_file(full, file_strategy, header=file_header, expected_size=size)
            if i in hashed_idx
            else ""
        )
        record = json.dumps([rel, size, digest], ensure_ascii=False)
        h.update(record.encode("utf-8") + b"\n")
    return h.hexdigest()
