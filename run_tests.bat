@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
".venv\Scripts\python.exe" tests\test_pages.py
".venv\Scripts\python.exe" -m pytest tests -q
pause
