@echo off
cd /d "%~dp0"
if /i "%~1"=="authorize" (
  ".venv\Scripts\python.exe" bridge.py authorize "%~2"
  exit /b
)
if /i "%~1"=="debug" (
  ".venv\Scripts\python.exe" worker.py
  exit /b
)
".venv\Scripts\python.exe" bridge.py start
if errorlevel 1 pause
