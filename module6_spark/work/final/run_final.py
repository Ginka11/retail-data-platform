"""Run the supplied plain Python notebook with the existing Spark container."""
from contextlib import redirect_stdout
from datetime import datetime, timezone
from importlib.util import find_spec
from io import StringIO
from pathlib import Path
import os
import sys

import nbformat

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "module6_spark_final.ipynb"


def main():
    os.chdir(ROOT)
    if find_spec("pyspark") is None and os.getenv("SPARK_HOME"):
        lib = Path(os.environ["SPARK_HOME"]) / "python" / "lib"
        sys.path[:0] = [str(p) for p in lib.glob("*.zip")]
    os.environ["PYSPARK_PYTHON"] = sys.executable
    nb = nbformat.read(SOURCE, as_version=4)
    nbformat.validate(nb)
    now = datetime.now(timezone.utc)
    dest = ROOT / "results" / now.strftime("%Y%m%d_%H%M%S_%f")
    context = {"__name__": "__main__"}
    parts = ["Module 6 | Spark search analytics and sales forecast",
             f"Run started (UTC)  {now.isoformat()}"]
    count = 0
    try:
        for cell in nb.cells:
            if cell.cell_type == "markdown":
                parts.append(cell.source.replace("**", "").replace(chr(96), "").lstrip("# "))
                continue
            if cell.cell_type != "code":
                continue
            count += 1
            print(f"Cell {count} | {cell.source.splitlines()[0]}")
            stream = StringIO()
            with redirect_stdout(stream):
                exec(compile(cell.source, f"<cell {count}>", "exec"), context)
            output = stream.getvalue()
            print(output, end="")
            cell.execution_count = count
            cell.outputs = [nbformat.v4.new_output("stream", name="stdout", text=output)] if output else []
            parts.append(f"Code [{count}]\n{cell.source}")
            if output:
                parts.append(f"Output [{count}]\n{output.rstrip()}")
    finally:
        if "spark" in context:
            context["spark"].stop()

    nbformat.validate(nb)
    dest.mkdir(parents=True)
    executed = dest / "module6_spark_final_executed.ipynb"
    report = dest / "module6_spark_final.txt"
    nbformat.write(nb, executed)
    report.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    nbformat.validate(nbformat.read(executed, as_version=4))
    if not report.stat().st_size:
        raise IOError("The report was empty.")
    print(f"SUCCESS | work/final/results/{dest.name}")


if __name__ == "__main__":
    main()
