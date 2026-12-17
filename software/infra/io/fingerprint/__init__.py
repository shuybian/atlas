from __future__ import annotations

import stat
import warnings
from pathlib import Path

from .composite import hash_path
from .strategies import fixed_budget_spans, full_spans
from .walk import walk_dir

FP_DIR_FILE_LIMIT = 16
DEFAULT_WARN_BYTES = 256 * 1024 * 1024  # 256 MiB


def fingerprint(path: str | Path) -> str:
    """全平台唯一身份指纹（固定预算算法，不接受配置切换以防身份分裂）。"""
    return hash_path(
        path,
        fixed_budget_spans,
        file_prefix="fp-v1",
        dir_prefix="dir-fp-v1",
        file_header="fp-v1",
        dir_file_limit=FP_DIR_FILE_LIMIT,
    )


def integrity_hash(
    path: str | Path,
    *,
    warn_bytes: int | None = DEFAULT_WARN_BYTES,
) -> str:
    """可选全量字节完整性校验（不参与 run_id），超过 warn_bytes 先发 ResourceWarning。"""
    p = Path(path)
    st = p.stat()
    if stat.S_ISDIR(st.st_mode):
        entries = walk_dir(p)
        total_size = sum(size for _, _, size in entries)
    elif stat.S_ISREG(st.st_mode):
        entries = None
        total_size = st.st_size
    else:
        raise ValueError(f"Unsupported path type (expected file or dir): {p}")

    if warn_bytes is not None and total_size > warn_bytes:
        size_mb = total_size / (1024 * 1024)
        warnings.warn(
            f"Full SHA-256 integrity check on large target ({size_mb:.1f} MiB): {p}",
            ResourceWarning,
            stacklevel=2,
        )

    return hash_path(
        p,
        full_spans,
        file_prefix="sha256",
        dir_prefix="dir-sha256-v1",
        file_header=None,
        dir_file_limit=None,
        prewalked=entries,
    )
