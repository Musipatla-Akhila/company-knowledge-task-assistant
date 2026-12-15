@echo off
setlocal
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher (py) was not found. Install Python 3.14.7 and enable the launcher.
  pause
  exit /b 1
)
py -3.14 --version
if errorlevel 1 (
  echo Python 3.14 was not found. Install Python 3.14.7 first.
  pause
  exit /b 1
)
if not exist .venv (
  py -3.14 -m venv .venv
  if errorlevel 1 exit /b 1
)
.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
if not exist .env copy .env.example .env
findstr /C:"put_your_google_ai_studio_key_here" .env >nul
if %errorlevel%==0 (
  echo.
  echo Add your Google API key to .env, then run this file again.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m streamlit run app.py
