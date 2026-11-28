@echo off
title AudiQR Local Bridge
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 bridge.py
) else (
  python bridge.py
)
if errorlevel 1 (
  echo.
  echo Python 3 was not found. Install Python 3 from https://www.python.org/downloads/
  echo During setup, tick "Add Python to PATH".
  pause
)
