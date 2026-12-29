@echo off
cd /d %~dp0
where python >nul 2>nul
if %errorlevel%==0 (
  python main.py
) else (
  where py >nul 2>nul
  if %errorlevel%==0 (
    py -3 main.py
  ) else (
    echo Python not found. Install Python 3.10+ from python.org and tick "Add python.exe to PATH".
  )
)
pause
