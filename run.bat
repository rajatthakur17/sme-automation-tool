@echo off
echo ========================================================
echo Starting SME Automation Tool...
echo ========================================================

:: Change directory to the script's location (project root)
cd /d "%~dp0"

:: detailed generic debug info
echo Current Directory: %CD%
echo Python Version:
python --version

:: Add src to PYTHONPATH just in case
set PYTHONPATH=%PYTHONPATH%;%~dp0src

:: Run the Streamlit app
echo Running Streamlit...
python -m streamlit run src\ui\app.py

:: Check exit code
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    echo ERROR: The application exited with code %ERRORLEVEL%.
    echo Please review the error messages above.
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    pause
) else (
    echo.
    echo Application stopped gracefully.
    pause
)
