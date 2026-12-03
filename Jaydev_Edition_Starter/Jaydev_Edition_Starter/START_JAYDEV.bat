@echo off
cd /d "%~dp0"
echo ==========================================
echo          JAYDEV EDITION STARTER
echo ==========================================
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo FFmpeg was not found. Install FFmpeg and add it to PATH.
  pause
  exit /b 1
)
if not exist ".venv" (
  echo Creating Python environment...
  py -m venv .venv
)
call .venv\Scripts\activate.bat
echo Installing app requirements...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Starting Jaydev Edition...
start "" http://127.0.0.1:8000
python -m uvicorn app:app --host 127.0.0.1 --port 8000
pause
