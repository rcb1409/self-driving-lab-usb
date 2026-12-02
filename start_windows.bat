@echo off
rem Double-click to open the notebook on Windows.
rem The first start installs uv (a small Python tool) and the packages: a few minutes.
cd /d "%~dp0"
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where uv >nul 2>nul
if not errorlevel 1 goto start
echo Installing uv (one time)...
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
if errorlevel 1 goto end

:start
echo Starting JupyterLab. Your browser will open the notebook.
echo Keep this window open while you work. Close it to stop.
uv run --no-project --python ">=3.10" --with-requirements requirements.txt jupyter lab self_driving_lab.ipynb

:end
pause
