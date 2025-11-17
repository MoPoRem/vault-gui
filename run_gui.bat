@echo off
REM Windows Batch Launcher for Vault GUI Application
REM This script activates the virtual environment and launches the GUI

echo Starting Vault GUI Application...
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please ensure the virtual environment is set up in the current directory.
    echo Run: python -m venv venv
    echo Then: venv\Scripts\activate
    echo Then: pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call "venv\Scripts\activate.bat"
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment!
    echo Please check that the virtual environment is properly configured.
    echo.
    pause
    exit /b 1
)

REM Check if main.py exists
if not exist "main.py" (
    echo ERROR: main.py not found in current directory!
    echo Please ensure you are running this script from the vaultv2 directory.
    echo.
    pause
    exit /b 1
)

REM Launch the GUI application
echo Launching Vault GUI...
echo.
python main.py "Pooria$47#"
set GUI_EXIT_CODE=%errorlevel%

REM Handle application exit
echo.
if %GUI_EXIT_CODE% equ 0 (
    echo Vault GUI closed successfully.
) else (
    echo Vault GUI exited with error code: %GUI_EXIT_CODE%
    echo.
    echo Common issues:
    echo - Missing dependencies: Run 'pip install -r requirements.txt'
    echo - Database issues: Check if servers.db is accessible
    echo - Permission issues: Run as administrator if needed
    echo.
)

REM Deactivate virtual environment
call deactivate 2>nul

echo.
echo Press any key to exit...
pause >nul