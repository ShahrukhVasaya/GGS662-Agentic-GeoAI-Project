@echo off
rem Run the numbered reproduction steps in order, each through harness\run_py.bat (Windows; the tested platform).
rem 00 and 01 must pass. Steps 02-05 need the data (see data\README.md): without it each stops with exit code 3,
rem "data not included", and the run goes on. 06 needs no data. There is no step for the locked test.
rem Usage (from any folder):  reproduce\run_all.bat
setlocal enabledelayedexpansion
cd /d "%~dp0.."
set "RP=harness\run_py.bat"

for %%S in (00_check_environment 01_verify_freeze) do (
    echo ===== %%S
    call %RP% -B reproduce\%%S.py
    if !ERRORLEVEL! neq 0 (
        echo %%S failed with exit code !ERRORLEVEL!; stopping.
        exit /b 1
    )
)

set "SKIPPED="
for %%S in (02_build_benchmark 03_run_baselines_dev 04_run_methods_dev 05_bootstrap_stats 06_make_tables_figures) do (
    echo ===== %%S
    call %RP% -B reproduce\%%S.py
    set "RC=!ERRORLEVEL!"
    if !RC! equ 3 (
        set "SKIPPED=!SKIPPED! %%S"
    ) else if !RC! neq 0 (
        echo %%S failed with exit code !RC!; stopping.
        exit /b 1
    )
)

echo =====
if defined SKIPPED (
    echo Done. Skipped for lack of data:!SKIPPED!
) else (
    echo Done. All steps ran.
)
exit /b 0
