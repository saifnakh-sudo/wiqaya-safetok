@echo off
setlocal
pushd "%~dp0"
set "WIQAYA_PYTHON=python"
if exist "..\.venv\Scripts\python.exe" set "WIQAYA_PYTHON=%~dp0..\.venv\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "WIQAYA_PYTHON=%~dp0.venv\Scripts\python.exe"
"%WIQAYA_PYTHON%" -c "import flask, openai" >nul 2>&1
if errorlevel 1 (
    echo Required Python packages are missing. Install requirements.txt in the project environment first.
    popd
    exit /b 1
)
if /i "%~1"=="--check" (
    echo WIQAYA Python environment: ready. No API requests made.
    popd
    exit /b 0
)
if not defined WIQAYA_PORT set "WIQAYA_PORT=5050"
if not defined WIQAYA_AI_CALL_LIMIT set "WIQAYA_AI_CALL_LIMIT=unlimited"
if not exist "wiqaya.db" (
    "%WIQAYA_PYTHON%" seed_database.py
    if errorlevel 1 (
        popd
        exit /b 1
    )
)
"%WIQAYA_PYTHON%" app.py
set "WIQAYA_EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %WIQAYA_EXIT_CODE%
