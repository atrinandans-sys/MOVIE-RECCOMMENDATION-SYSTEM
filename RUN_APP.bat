@echo off
title CineMatch - Movie Recommender
color 0C

echo.
echo  ============================================
echo        CINEMATCH - Movie Recommender
echo  ============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0E
    echo  [ERROR] Python is not installed or not in PATH!
    echo.
    echo  Please install Python from: https://python.org/downloads
    echo  Make sure to check "Add Python to PATH" during install.
    echo.
    pause
    exit /b
)

echo  [OK] Python found!
echo.

:: Install dependencies silently if not already installed
echo  Checking dependencies...
pip show streamlit >nul 2>&1
if %errorlevel% neq 0 (
    echo  Installing required packages (first time only)...
    echo  Please wait, this may take 1-2 minutes...
    echo.
    pip install streamlit pandas scikit-learn -q
    echo.
    echo  [OK] Packages installed!
) else (
    echo  [OK] All packages ready!
)

echo.
echo  ============================================
echo   Starting CineMatch...
echo   Opening in your browser automatically...
echo  ============================================
echo.
echo   To STOP the app, close this window or
echo   press Ctrl + C
echo.

:: Launch the app
streamlit run app.py --server.headless false

pause
