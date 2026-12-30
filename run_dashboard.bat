@echo off
setlocal
title IPL Analytics dashboard (close this window to stop)
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo The one-time setup has not been run yet. Running it now ...
  call setup_windows.bat
)
echo Starting the dashboard - your browser will open at http://localhost:8501
echo (Keep this window open while you use the dashboard. Close it to stop.)
".venv\Scripts\python.exe" -m streamlit run app.py
pause
