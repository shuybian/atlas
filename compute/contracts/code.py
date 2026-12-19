"""Python source identity is independent of the installation directory."""

from pathlib import Path
import sys
from importlib.metadata import version
from .signature import digest, sha
from .values import require

IGNORE = {"tests", "test", "__pycache__", "build", "dist", "tmp", "temp", "scratch"}


def included(path: Path) -> bool:
    return (
        not any(k in IGNORE or k.startswith((".", "~", "#")) for k in path.parts)
        and not path.name.startswith(("test_", "tmp_", "temp_"))
        and not path.name.endswith(("_test.py", ".tmp.py", ".bak.py", "_tmp.py"))
    )


def code_signature(root=None) -> str:
    path = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    files = {
        p.relative_to(path).as_posix(): sha(p)
        for p in sorted(path.rglob("*.py"))
        if included(p.relative_to(path))
    }
    require(bool(files), "No Python sources")
    return digest(files)


def runtime_versions(operation):
    libs = ("numpy", "pandas", "anndata", "scipy", "h5py")
    if operation in {"scvi", "scanvi", "encode"}:
        libs += ("scvi-tools", "torch", "lightning")
    extra = {
        "graph": ("scanpy", "umap-learn"),
        "leiden": ("scanpy", "igraph"),
        "umap": ("scanpy", "umap-learn"),
        "distance": ("scikit-learn",),
        "deg": ("scanpy",),
    }
    if operation in {"embedding", "filterplot", "subsets", "diagnostics"}:
        libs += ("matplotlib", "seaborn")
    return dict(
        python=sys.version.split()[0],
        **{lib: version(lib) for lib in libs + extra.get(operation, ())},
    )


if __name__ == "__main__":
    assert included(Path("domain/knn.py")) and not included(Path("tests/debug.py"))
