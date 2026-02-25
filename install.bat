@echo off
setlocal enabledelayedexpansion

:: Downloads Organizer Pro - Windows Installer
:: GitHub: akbrdhia/script-download-organizer

echo ================================================
echo       SCRIPT DOWNLOAD ORGANIZER INSTALLER       
echo ================================================
echo.

:: 1. Check for Python
printf "  > Checking dependencies... "
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo FAILED
    echo     Error: Python is not installed or not in PATH.
    pause
    exit /b 1
)
echo OK

:: 2. Set Paths
set "INSTALL_DIR=%USERPROFILE%\.downloads-organizer"
set "BIN_DIR=%LOCALAPPDATA%\bin"

if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
if not exist "%BIN_DIR%" mkdir "%BIN_DIR%"

:: 3. Sync Source Files
echo   > Syncing source files...
xcopy /s /e /y /q /exclude:install.sh . "%INSTALL_DIR%" >nul
echo     DONE

:: 4. Setup Virtual Environment
echo   > Setting up environment...
cd /d "%INSTALL_DIR%"
python -m venv venv >nul
call venv\Scripts\activate.bat
python -m pip install --upgrade pip >nul
python -m pip install -e . >nul
echo     DONE

:: 5. Create executable wrapper (organize.bat)
echo   > Finalizing binary...
(
echo @echo off
echo "%INSTALL_DIR%\venv\Scripts\organize.exe" %%*
) > "%BIN_DIR%\organize.bat"
echo     DONE

:: 6. Add to PATH automatically if needed
echo   > Checking PATH configuration...
powershell -Command "[Environment]::GetEnvironmentVariable('Path', 'User')" | findstr /i /c:"%BIN_DIR%" >nul
if %errorlevel% neq 0 (
    echo REPAIRED
    setx PATH "%PATH%;%BIN_DIR%" >nul
    echo     Added %BIN_DIR% to User PATH
) else (
    echo OK
)

echo.
echo ------------------------------------------------
echo        INSTALLATION COMPLETED SUCCESSFULLY!     
echo ------------------------------------------------
echo.
echo   Type organize to start.
echo   Note: You may need to RESTART your terminal for changes to take effect.
echo.
pause
