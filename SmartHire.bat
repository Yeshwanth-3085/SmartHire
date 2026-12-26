@echo off
setlocal
cd /d "%~dp0"
echo ==========================
echo      SmartHire Server
echo    Press Ctrl+C to stop
echo ==========================
echo.

if exist "venv\Scripts\python.exe" (
    if exist "venv\Scripts\uvicorn.exe" goto :start_app
)

echo [Setup] Virtual environment not found or incomplete. Setting up...

set "SYS_PYTHON="
python --version >nul 2>&1
if not errorlevel 1 (
    set "SYS_PYTHON=python"
) else (
    py --version >nul 2>&1
    if not errorlevel 1 set "SYS_PYTHON=py"
)

if "%SYS_PYTHON%"=="" (
    echo [Error] Python was not found in PATH. Please install Python 3.13+ first.
    pause
    exit /b 1
)

if not exist "venv\Scripts\python.exe" (
    echo [Setup] Creating virtual environment...
    %SYS_PYTHON% -m venv venv
    if errorlevel 1 (
        echo [Error] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

echo [Setup] Installing dependencies from requirements.txt...
"venv\Scripts\python.exe" -m pip install --upgrade pip
"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [Error] Failed to install dependencies.
    pause
    exit /b 1
)

echo [Setup] Downloading spaCy NLP model...
"venv\Scripts\python.exe" -c "import subprocess, sys; from app.config import SPACY_MODEL; subprocess.check_call([sys.executable, '-m', 'spacy', 'download', SPACY_MODEL or 'en_core_web_sm'])"
if errorlevel 1 (
    echo [Warning] Failed to download spaCy model. Continuing with regex skill extraction fallback...
)

echo [Setup] Environment setup complete!
echo.

:start_app
"venv\Scripts\python.exe" run.py
pause
