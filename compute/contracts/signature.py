"""SHA-256 over content. A directory entry name is significant only below the root."""

from pathlib import Path
import hashlib
from .values import encoded, require


def digest(value) -> str:
    return hashlib.sha256(encoded(value).encode("utf8")).hexdigest()


def sha(path) -> str:
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def inventory(folder) -> dict[str, str]:
    root = Path(folder)
    require(root.is_dir(), f"Not a directory: {root}")
    paths = sorted(root.rglob("*"))
    require(
        not any(p.is_symlink() for p in paths),
        "Symlinks within an artifact are not supported",
    )
    return {p.relative_to(root).as_posix(): sha(p) for p in paths if p.is_file()}


def describe(path) -> dict:
    root = Path(path).resolve(strict=True)
    if root.is_file():
        return dict(signature=sha(root), byte_size=root.stat().st_size)
    items = inventory(root)
    folders = sorted(
        p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_dir()
    )
    return dict(
        signature=digest([folders, items]),
        byte_size=sum((root / k).stat().st_size for k in items),
    )


def content_signature(path) -> str:
    return describe(path)["signature"]


if __name__ == "__main__":
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as tmp:
        item = Path(tmp) / "a"
        item.write_bytes(b"A")
        assert content_signature(item) == content_signature(
            item.rename(Path(tmp) / "b")
        )
