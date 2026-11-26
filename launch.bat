@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto venv
where py >nul 2>nul
if not errorlevel 1 goto launcher
python app.py
exit /b %ERRORLEVEL%

:venv
".venv\Scripts\python.exe" app.py
exit /b %ERRORLEVEL%

:launcher
py -3 app.py
exit /b %ERRORLEVEL%
