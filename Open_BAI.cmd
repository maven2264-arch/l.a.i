@echo off
setlocal
cd /d "%~dp0"

set "PY_CMD="
where py >nul 2>nul
if %errorlevel%==0 set "PY_CMD=py -3"
if not defined PY_CMD (
  where python >nul 2>nul
  if %errorlevel%==0 set "PY_CMD=python"
)

if not defined PY_CMD (
  echo Could not find Python launcher. Install Python and try again.
  pause
  exit /b 1
)

%PY_CMD% -m LAI.runtime.desktop_launcher --profile bai
exit /b %errorlevel%
