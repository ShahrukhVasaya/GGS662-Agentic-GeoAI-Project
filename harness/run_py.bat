@echo off
rem Run the planA Python with the environment's DLL folders on PATH (as "conda activate planA" does).
rem Without them numpy BLAS calls crash on this machine (Windows error 0xc06d007f).
rem Usage: run_py.bat [python arguments]
setlocal
set "PLANA=%USERPROFILE%\miniconda3\envs\planA"
set "PATH=%PLANA%;%PLANA%\Library\mingw-w64\bin;%PLANA%\Library\usr\bin;%PLANA%\Library\bin;%PLANA%\Scripts;%PATH%"
"%PLANA%\python.exe" %*
exit /b %ERRORLEVEL%
