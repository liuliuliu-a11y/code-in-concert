@echo off
setlocal EnableExtensions
pushd "%~dp0"
set "PYTHONUTF8=1"
set "UV_LINK_MODE=copy"
if exist ".venv\Scripts\python.exe" goto ready
where uv >nul 2>nul
if errorlevel 1 goto standard
uv venv --python 3.13 .venv
if errorlevel 1 goto failed
uv pip install --python ".venv\Scripts\python.exe" -r requirements.txt
if errorlevel 1 goto failed
goto ready
:standard
where py >nul 2>nul
if errorlevel 1 goto justpython
py -3 -m venv .venv
if errorlevel 1 goto failed
goto depends
:justpython
python -m venv .venv
if errorlevel 1 goto failed
:depends
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
:ready
".venv\Scripts\python.exe" -c "import numpy,scipy,soundfile,mido,PIL,moderngl" >nul 2>nul
if not errorlevel 1 goto compose
where uv >nul 2>nul
if errorlevel 1 goto depends
uv pip install --python ".venv\Scripts\python.exe" -r requirements.txt
if errorlevel 1 goto failed
:compose
".venv\Scripts\python.exe" -u render.py %*
if errorlevel 1 goto failed
if not "%~1"=="" goto done
echo Finished. Open build\BorrowedHands.mp4 for the complete film.
start "" "%~dp0build\BorrowedHands.mp4"
:done
popd
exit /b 0
:failed
echo The render failed. See README.md for Python and graphics requirements.
if "%~1"=="" pause
popd
exit /b 1
