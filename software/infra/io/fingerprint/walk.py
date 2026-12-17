from __future__ import annotations

import os
import stat
from pathlib import Path

DirEntry = tuple[str, Path, int]  # (posix_rel_path, full_path, size)


def walk_dir(root: str | Path) -> list[DirEntry]:
    """收集目录内全部普通文件，禁止目录内部软链接或特殊设备文件。"""
    base = Path(root)
    entries: list[DirEntry] = []
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        dirnames.sort()
        cur = Path(dirpath)
        for d in dirnames:
            sub = cur / d
            if sub.is_symlink():
                raise ValueError(f"Symlink directory not allowed inside target: {sub}")
        for name in sorted(filenames):
            full = cur / name
            lst = full.lstat()
            if stat.S_ISLNK(lst.st_mode):
                raise ValueError(f"Symlink not allowed inside target: {full}")
            if not stat.S_ISREG(lst.st_mode):
                raise ValueError(f"Non-regular file not allowed inside target: {full}")
            entries.append((full.relative_to(base).as_posix(), full, lst.st_size))
    entries.sort(key=lambda item: item[0])
    return entries
