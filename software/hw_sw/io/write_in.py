from pathlib import Path


def write_in(path, vals):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        if isinstance(vals, (list, tuple)):
            for v in vals:
                f.write(f"{v}\n")
        else:
            f.write(f"{vals}\n")