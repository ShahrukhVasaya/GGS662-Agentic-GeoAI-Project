"""Step 00. Check that the running Python environment matches the pins in environment.yml.

Purpose   Results depend on library versions (numpy percentiles, scipy KD-trees, scikit-learn). This step compares
          every pinned package with the installed version before anything is run.
Inputs    environment.yml
Outputs   printed table only; exit code 1 if a pin does not match or a package is missing.
Runtime   a few seconds. Needs no data.
Run       harness\\run_py.bat -B reproduce\\00_check_environment.py
"""
import platform
import re
import sys
from importlib import metadata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repro_lib as R  # noqa: E402

ENV_FILE = R.ROOT / "environment.yml"


def pins(path=ENV_FILE):
    """{package: version} from 'name=ver' (conda) and 'name==ver' (pip) lines of environment.yml."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*-\s*([A-Za-z0-9_.\-]+)\s*==?\s*([0-9][^\s#]*)\s*(#.*)?$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def installed(name):
    if name == "python":
        return platform.python_version()
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def main():
    # 1. Read the pins. Why: environment.yml is the single record of the versions used for the results.
    p = pins()
    assert "python" in p and "numpy" in p, "environment.yml has no python or numpy pin"
    print(f"Step 1: {len(p)} pins read from environment.yml")

    # 2. Compare each pin with what is installed.
    rows = [(name, want, installed(name)) for name, want in p.items()]
    width = max(len(n) for n, _, _ in rows)
    bad = []
    for name, want, got in rows:
        ok = got == want
        bad += [] if ok else [name]
        print(f"  {name:<{width}}  pinned {want:<12} installed {str(got):<12} {'ok' if ok else 'DIFFERENT'}")
    print(f"Step 2: {len(rows) - len(bad)} of {len(rows)} match")
    if bad:
        print("Not matching: " + ", ".join(bad))
        return 1
    R.checks_passed("environment matches environment.yml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
