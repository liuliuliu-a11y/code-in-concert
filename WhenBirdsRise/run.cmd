@echo off
setlocal EnableExtensions
pushd "%~dp0"
set "PYTHONUTF8=1"
set "UV_LINK_MODE=copy"
if exist ".venv\Scripts\python.exe" goto validate
where uv >nul 2>nul
if errorlevel 1 goto standard
uv venv --python 3.13 .venv
if errorlevel 1 goto failed
goto installuv
:standard
where py >nul 2>nul
if errorlevel 1 goto systempython
py -3 -m venv .venv
if errorlevel 1 goto failed
goto installpip
:systempython
python -m venv .venv
if errorlevel 1 goto failed
goto installpip
:validate
".venv\Scripts\python.exe" -c "import scipy,numpy,soundfile,soxr,mido,moderngl,PIL,pyloudnorm,imageio_ffmpeg" >nul 2>nul
if not errorlevel 1 goto render
where uv >nul 2>nul
if errorlevel 1 goto installpip
:installuv
uv pip install --python ".venv\Scripts\python.exe" -r requirements.txt
if errorlevel 1 goto failed
goto render
:installpip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
:render
".venv\Scripts\python.exe" -X utf8 -u render.py %*
if errorlevel 1 goto failed
if "%~1"=="" start "" "%~dp0build\delivery\Birds.mp4"
popd
exit /b 0
:failed
echo The concert could not be rebuilt. Read the last error and README.md.
if "%~1"=="" pause
popd
exit /b 1
