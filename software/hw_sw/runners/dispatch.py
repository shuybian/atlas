import importlib
import sys
from pathlib import Path

PROJECT_ROOT = Path.cwd()
if not (PROJECT_ROOT / "software").is_dir():
    PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from software.hw_sw.breakpoint.read_bp import read_bp
from software.hw_sw.breakpoint.write_bp import write_bp


if __name__ == "__main__":
    op_name = snakemake.params.op
    op_params = {k: v for k, v in snakemake.params.items() if k != "op"}

    inputs_data = {
        key: read_bp(path)
        for key, path in snakemake.input.items()
    }

    module = importlib.import_module(f"software.hw_sw.compute.{op_name}")
    outputs_data = module.run(inputs_data, op_params)

    for key, out_path in snakemake.output.items():
        write_bp(out_path, outputs_data[key])