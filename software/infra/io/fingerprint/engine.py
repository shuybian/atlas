from __future__ import annotations

import hashlib
import os
import stat
from pathlib import Path
from typing import BinaryIO

from .strategies import SpanStrategy

CHUNK_SIZE = 1024 * 1024  # 1 MiB 恒定内存流式读取


def hash_file(
    path: str | Path,
    strategy: SpanStrategy,
    *,
    header: str | None = None,
    expected_size: int | None = None,
    chunk_size: int = CHUNK_SIZE,
) -> str:
    """唯一文件读取引擎。header=None 时输出与 sha256sum 比特一致的原始 SHA-256。"""
    p = Path(path)
    f, before = _open_regular(p, expected_size)
    with f:
        h = hashlib.sha256()
        if header is not None:
            h.update(f"{header}\0{before.st_size}\0".encode("ascii"))
        for offset, length in strategy(before.st_size):
            if header is not None:
                h.update(f"{offset}\0{length}\0".encode("ascii"))
            _feed_span(h, f, offset, length, chunk_size, p)
        _check_unchanged(p, f.fileno(), before)
    return h.hexdigest()


def _open_regular(path: Path, expected_size: int | None) -> tuple[BinaryIO, os.stat_result]:
    st = path.stat()
    if not stat.S_ISREG(st.st_mode):
        raise ValueError(f"Expected regular file: {path}")
    f = path.open("rb")
    try:
        before = os.fstat(f.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError(f"Expected regular file: {path}")
        if expected_size is not None and before.st_size != expected_size:
            raise RuntimeError(f"File size changed before read: {path}")
        return f, before
    except Exception:
        f.close()
        raise


def _feed_span(h, f: BinaryIO, offset: int, length: int, chunk_size: int, path: Path) -> None:
    f.seek(offset)
    remaining = length
    while remaining > 0:
        chunk = f.read(min(chunk_size, remaining))
        if not chunk:
            raise RuntimeError(f"File truncated during hashing: {path}")
        h.update(chunk)
        remaining -= len(chunk)


def _check_unchanged(path: Path, fd: int, before: os.stat_result) -> None:
    # 仅检测读取期间并发改写；mtime 绝不参与哈希计算
    after = os.fstat(fd)
    if after.st_size != before.st_size or after.st_mtime_ns != before.st_mtime_ns:
        raise RuntimeError(f"File changed during hashing: {path}")
