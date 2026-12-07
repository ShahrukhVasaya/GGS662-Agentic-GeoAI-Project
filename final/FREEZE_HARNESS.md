# Harness freeze (for final/run_locked_once_v2.py)

Written: 2026-12-03 17:59:34 -0500 (Block 4b), by sha256sum. Paths are relative to 05_PlanA.

run_locked_once_v2.py and every LOCKED loader in harness/locked_lib_v2.py refuse unless every file below matches.
After the methods are loaded, every module loaded from inside 05_PlanA must be a file listed here or in FREEZE.md.
The list covers the harness code used at run time, the scripts the loader imports (planA_config, crown_p95,
nuisance_v3, noise_v4), config_v2.ini (paths and window roles) and final/FREEZE.md itself, so FREEZE.md cannot be edited
together with a frozen file. This file cannot hold its own hash; that one is in logs/block2_log.md (Block 4b).

| file | SHA-256 |
|---|---|
| harness/loader.py | 7e9e15ae6ef1bede502566a39286b06fc1b55701f290b4057829a7267de2bca0 |
| harness/scorer.py | 61ee06c913b3e13d1023c1383d3b8e12caba6fe436ada8af0380396626e5c65a |
| harness/locked_lib_v2.py | b13c9c4f2c5d16bc1501c6ae249e5f082da1f4809fb04220c2bc00d3ca5f0770 |
| harness/b2plus.py | 4881e53f363a729f7039c458a0a86caa69c6e07d91efe4680eb9a07b2cae7957 |
| harness/baselines.py | 31149031fe2e6bf186d2bdf20ae2ebf4bb3632349e9cea035aa6b27a156b72ef |
| harness/method.py | e39cc6fdcfe9e82da10287e3c0cec0e24882ccfec4df15a9293ff59d1b8bbaf7 |
| final/run_locked_once_v2.py | d5010089cd2b3a3f39a2ee3b0ff3ab385937d20e757364b67f44f2e49cc7428b |
| scripts/planA_config.py | ce9acbdf71f650e7543e429cc414be7be7ff7156dfb527bef01a0b6e057f8321 |
| scripts/crown_p95.py | fd0de8480e5057ffad9a2a33c4e8c5a942a9a341ba206960c4b114d4161f3899 |
| scripts/nuisance_v3.py | ab0825f80ef91ea37bde6a2969a70f5a32607bccdbfb1f83e2325de9560f16ef |
| scripts/noise_v4.py | 171bbdbd9e2b67521a5d530dd300077e0aa0fc31f1830502a3d4149f2e4c619f |
| config_v2.ini | 5fd036ca8f7f59023cd04bd8fdf3db0177f3c08e360f40ab2dc21cc9f108737d |
| final/FREEZE.md | f9269f92bc4b01c8dc235884ca387e85fb1323e9349ebf2effb18b5286ee40bf |
