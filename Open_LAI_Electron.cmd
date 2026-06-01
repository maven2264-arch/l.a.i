@echo off
REM LAI Desktop Electron Launcher
REM Starts the Python runtime and launches the Electron app

setlocal enabledelayedexpansion

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

echo.
echo ========================================
echo      LAI Desktop Application
echo ========================================
echo.

REM Check if Node.js is installed
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH.
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

REM Check if Python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [1/3] Checking Electron dependencies...
if not exist "electron\node_modules\" (
    echo Installing npm packages...
    cd electron
    call npm install
    cd ..
)

echo.
echo [2/3] Preparing LAI Desktop App...

echo [TIP] The app may take up to 20 seconds to boot the AI core. Please wait.

echo.
echo [3/3] Launching LAI Desktop App...
cd electron
call npm start
cd ..

endlocal
