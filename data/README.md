# Data statement

## What is not in this repository, and why

The LiDAR data are not public. None of the following is included:

- the source data: the LiDAR point clouds, the 1 m digital terrain model (DTM), the crown outlines of the
  two windows and the data registry (named in `config_v2.ini [paths]`, `[point_cloud]` and `[window:...]`);
- the benchmark built from them: `benchmark_v2/`, `key_v2/`, `key_v3/`, `key_v4/`, `benchmark_v4T/`, `key_v4T/`
  (epoch point files, crown layers, truth tables);
- every per-crown file: out-of-fold and locked-test predictions, per-crown features;
- the agent traces (`runs/runN/traces/`) and the research notebooks of the agent runs;
- `config.ini`, the version 1 configuration (see below for why the code still needs a file of that name).

What is included: code, the configuration `config_v2.ini` (frozen; every path in it is relative, and it holds no
absolute path, user name or machine name), `config_template.ini` (the same keys with placeholders), documents,
aggregate result tables and figures (`docs/PUBLISHING_APPROVAL.md`).

## How to request the data

The LiDAR data are not public. Requests should go to Dr Konrad Wessels, George Mason University.

## Where the data go if you have them

The code finds everything relative to the repository root. `harness/loader.py` reads `config_v2.ini` and the
benchmark folders from the root. The source data go at the relative paths written in `config_v2.ini [paths]`; the
source paths point outside the repository folder, so place the data there or edit a working copy of the
configuration (an edited copy will no longer match its frozen SHA-256, and `reproduce/01_verify_freeze.py` will report
that one mismatch).

```
<repository root>/
  config_v2.ini         included; every path used by the version 4 loader and the builders
  config.ini            not included; see below
  benchmark_v2/ key_v2/ key_v3/ key_v4/ benchmark_v4T/ key_v4T/    written by reproduce/02_build_benchmark.py
```

`scripts/planA_config.py` (frozen) reads `config.ini` from the root when it is imported, and `harness/loader.py`
imports it, so a file of that name must exist although the version 4 loader takes every path from `config_v2.ini`.
**Untested:** a copy of `config_v2.ini` saved as `config.ini` should satisfy this, but it has not been tried with
the data. If the import fails, recreate `config.ini` from `config_template.ini`.

Without the data, `reproduce/02` to `05` stop with the message "data not included, see data/README.md" (exit code 3).
The tests, the walkthrough notebook and `reproduce/06` need no data.
