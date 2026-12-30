@echo off
setlocal
title IPL Analytics - one-time setup
cd /d "%~dp0"
echo ============================================================
echo   IPL Analytics - one-time setup (takes about 2-5 minutes)
echo ============================================================
echo.

rem --- find Python (the "py" launcher is installed by python.org's installer)
set PYCMD=
py -3 --version >nul 2>&1 && set PYCMD=py -3
if "%PYCMD%"=="" (
  python --version >nul 2>&1 && set PYCMD=python
)
if "%PYCMD%"=="" (
  echo [ERROR] Python was not found.
  echo.
  echo Please install Python 3.11, 3.12 or 3.13 from https://www.python.org/downloads/
  echo IMPORTANT: on the first installer screen tick "Add python.exe to PATH".
  echo Then run this file again.
  echo.
  pause
  exit /b 1
)
echo Using: %PYCMD%
%PYCMD% --version

if not exist ".venv\Scripts\python.exe" (
  echo Creating a private environment in the .venv folder ...
  %PYCMD% -m venv .venv
  if errorlevel 1 ( echo [ERROR] Could not create the environment. & pause & exit /b 1 )
)

echo Installing libraries (needs internet) ...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo [ERROR] Installing the libraries failed. Check your internet connection and try again.
  echo If it says the Python version is too old, install Python 3.11 or newer.
  pause
  exit /b 1
)

echo.
echo Checking the data files ...
".venv\Scripts\python.exe" -c "from ipl.data import build_model; m=build_model(); print('OK -', len(m.matches), 'matches loaded')"
if errorlevel 1 ( echo [ERROR] Data check failed. & pause & exit /b 1 )

echo.
echo ============================================================
echo   Setup finished.  Now double-click  run_dashboard.bat
echo ============================================================
pause
