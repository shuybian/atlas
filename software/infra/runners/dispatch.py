import importlib
import sys
from pathlib import Path

PROJECT_ROOT = Path.cwd()
if not (PROJECT_ROOT / "software").is_dir():
    PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from software.infra.io.fingerprint import fingerprint
from software.infra.registry import record


if __name__ == "__main__":
    op_name = snakemake.params.op
    op_params = {k: v for k, v in snakemake.params.items() if k != "op"}
    inputs = {k: Path(v) for k, v in snakemake.input.items()}
    outputs = {k: Path(v) for k, v in snakemake.output.items()}

    # 1. 算前防覆盖预检：防止算完 100G 才在落盘时报错
    for out_path in outputs.values():
        if out_path.exists() or out_path.is_symlink():
            raise FileExistsError(f"Refusing to overwrite existing output: {out_path}")
        out_path.parent.mkdir(parents=True, exist_ok=True)

    # 2. 算前强制哈希全部输入（含中间产物）与当前算子源码
    input_fps = {k: fingerprint(p) for k, p in sorted(inputs.items())}
    module = importlib.import_module(f"software.infra.compute.{op_name}")
    op_code_fp = fingerprint(module.__file__)

    # 3. 执行算子（统一传 Path，由算子按自身格式流式读写）
    module.run(inputs, outputs, op_params)

    # 4. 算后强制哈希全部输出（若漏写输出此处立刻抛 FileNotFoundError）
    output_fps = {k: fingerprint(p) for k, p in sorted(outputs.items())}

    record({
        "kind": "step",
        "run_id": snakemake.config.get("run_id"),
        "rule": snakemake.rule,
        "op": op_name,
        "op_code": op_code_fp,
        "inputs": input_fps,
        "outputs": output_fps,
        "params": op_params,
    })