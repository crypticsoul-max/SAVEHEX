@echo off
cd /d "%~dp0"
python savehex.py
if errorlevel 1 (
  echo.
  echo ENCRYPTED could not start. Check that Python 3.10+ is installed.
  pause
)
