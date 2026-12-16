@echo off
setlocal
cd /d "%~dp0"
if not exist "app.py" goto extract
if not exist "encoder.json" goto extract
if not exist "corpus.json" goto extract
if not exist "index.html" goto extract
python -c "import sys;sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 (
    python app.py
    goto end
)
py -3 -c "import sys;sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 (
    py -3 app.py
    goto end
)
echo Please install Python 3.9 or newer with PATH enabled.
goto end
:extract
echo Extract the entire ZIP first. Keep Start.bat, app.py and all project files together.
:end
pause
