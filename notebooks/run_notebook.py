"""Execute a notebook in place and save it with its outputs (nbclient, kernel python3 of the running environment).

Run       harness\\run_py.bat -B notebooks\\run_notebook.py notebooks\\01_walkthrough_synthetic.ipynb
Inputs    the notebook file; the kernel starts in the repository root.
Outputs   the same notebook, overwritten with fresh outputs.
Runtime   [not recorded]; the walkthrough fits each method several times on synthetic data.
"""
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    import nbformat
    from nbclient import NotebookClient
    path = Path(argv[1]).resolve()
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"          # no __pycache__ folders from the kernel
    if sys.platform == "win32":                           # zmq needs a selector event loop on Windows
        import asyncio
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    nb = nbformat.read(path, as_version=4)
    for i, cell in enumerate(nb.cells):                   # fixed cell ids (nbformat 4.5)
        cell.setdefault("id", f"cell-{i:02d}")
    t0 = time.time()
    NotebookClient(nb, timeout=3600, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
    nbformat.write(nb, path)
    print(f"executed and saved {path.relative_to(ROOT).as_posix()} in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
