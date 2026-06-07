@echo off
title CineMatch - Error Checker
color 0E

echo.
echo  ============================================
echo        CINEMATCH - Error Checker
echo  ============================================
echo.

echo  STEP 1 - Checking Python...
python --version
if %errorlevel% neq 0 (
    echo  [FAIL] Python not found!
    echo  Fix: Install Python from python.org
    echo        Check "Add Python to PATH" during install
    goto END
)
echo.

echo  STEP 2 - Checking pip...
pip --version
if %errorlevel% neq 0 (
    echo  [FAIL] pip not found!
    goto END
)
echo.

echo  STEP 3 - Installing packages...
pip install streamlit pandas scikit-learn
echo.

echo  STEP 4 - Checking folder files...
if not exist "app.py" (
    echo  [FAIL] app.py not found in this folder!
    echo  Make sure RUN_APP.bat and app.py are in the SAME folder
    goto END
)
if not exist "src\recommender.py" (
    echo  [FAIL] src\recommender.py not found!
    echo  Make sure recommender.py is inside the src folder
    goto END
)
if not exist "src\movies_data.py" (
    echo  [FAIL] src\movies_data.py not found!
    echo  Make sure movies_data.py is inside the src folder
    goto END
)
echo  [OK] All files found!
echo.

echo  STEP 5 - Launching app...
echo  Open your browser and go to: http://localhost:8501
echo.
start "" "http://localhost:8501"
streamlit run app.py --server.port 8501

:END
echo.
echo  ============================================
echo   Window will stay open - read errors above
echo  ============================================
pause
