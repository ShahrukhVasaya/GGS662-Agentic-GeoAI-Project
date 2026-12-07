"""Step 02. Build the benchmark (version 4) and the robustness set (v4T) from the source LiDAR data. Needs the data.

Purpose   The benchmark is "truth by construction": known LOSS and GROWTH edits are planted in real crowns, then a
          sparse epoch1 and a dense epoch2 are drawn. This step runs the original build scripts in scripts/, in the
          order they were run for the reported results:
            1. scripts/hash_sources_v2.py before  SHA-256 of the source inputs vs config_v2.ini [expected_sha256]
            2. scripts/build_benchmark_v2.py      benchmark_v2/ and key_v2/ (both windows, both variants)
            3. scripts/build_truth_v3.py          key_v3/ (per-crown common height scale u)
            4. scripts/build_truth_v4.py          key_v4/ (0.5 m floor and +-0.005 m noise; truth counts)
            5. scripts/build_v4T.py               benchmark_v4T/, key_v4T/ (DEV only; robustness set)
          The scripts are called unchanged; their settings (seeds, densities, edit sizes) come from config_v2.ini.
          Note: step 2 builds the files of BOTH windows, including the LOCKED window. Building them scores nothing,
          and no step in reproduce/ reads LOCKED files.
Inputs    config.ini and config_v2.ini at the repository root (copies of config_template.ini filled in), and the
          source data they point to (not included; see data/README.md).
Outputs   benchmark_v2/, key_v2/, key_v3/, key_v4/, benchmark_v4T/, key_v4T/ and the build logs named in the config.
          Every build script refuses to overwrite an existing output.
Runtime   [not recorded]; the builds read the full-density source point clouds.
Run       harness\\run_py.bat -B reproduce\\02_build_benchmark.py
"""
import configparser
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repro_lib as R  # noqa: E402

# (script, arguments, working folder) in the order used for the reported results
STEPS = (
    ("scripts/hash_sources_v2.py", ["before"], R.ROOT),
    ("scripts/build_benchmark_v2.py", [], R.SCRIPTS),
    ("scripts/build_truth_v3.py", [], R.SCRIPTS),
    ("scripts/build_truth_v4.py", [], R.SCRIPTS),
    ("scripts/build_v4T.py", [], R.ROOT),
)


MADE = ("benchmark_v2", "key_v2", "key_v3", "key_v4", "benchmark_v4T", "key_v4T")


def main():
    # 0. Already built? The build scripts refuse to overwrite, so a complete build is left as it is.
    present = [m for m in MADE if (R.ROOT / m).exists()]
    if len(present) == len(MADE):
        print("benchmark already built (all outputs present); nothing to do")
        return 0
    if present:
        print(f"partial build found ({', '.join(present)}); move these folders away and run again")
        return 1

    # 1. Check the inputs. Why: without the config files and the source data the builders cannot run.
    R.require_data(("config.ini", "config_v2.ini"))
    c = configparser.ConfigParser(inline_comment_prefixes=None); c.optionxform = str
    c.read(R.ROOT / "config_v2.ini", encoding="utf-8")
    src = (R.ROOT / c["paths"]["pc_dir"]).resolve()
    if "<" in c["paths"]["pc_dir"] or not src.exists():
        print(f"{R.DATA_MESSAGE} (config_v2.ini [paths] pc_dir does not point to an existing folder)")
        return R.DATA_MISSING_EXIT
    roles = sorted(c[s].get("role", "") for s in c.sections() if s.startswith("window:"))
    assert roles == ["DEV", "LOCKED"], f"expected one DEV and one LOCKED window in config_v2.ini, found {roles}"
    for s in STEPS:
        assert (R.ROOT / s[0]).exists(), f"missing {s[0]}"
    R.checks_passed("config files and source folder present; one DEV and one LOCKED window")

    # 2. Run each build script in its own process, in order; stop at the first failure.
    for script, args, cwd in STEPS:
        print(f"--- running {script} {' '.join(args)}", flush=True)
        r = subprocess.run([sys.executable, "-B", str(R.ROOT / script), *args], cwd=str(cwd))
        if r.returncode != 0:
            print(f"{script} failed (exit {r.returncode}); later steps not run")
            return 1

    # 3. Check the outputs exist.
    missing = [m for m in MADE if not (R.ROOT / m).exists()]
    assert not missing, f"build finished but outputs are missing: {missing}"
    R.checks_passed("benchmark version 4 and v4T built")
    return 0


if __name__ == "__main__":
    sys.exit(main())
