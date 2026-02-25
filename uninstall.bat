@echo off
setlocal enabledelayedexpansion

:: Downloads Organizer Pro - Windows Uninstaller
:: GitHub: akbrdhia/script-download-organizer

echo ================================================
echo       DOWNLOADS ORGANIZER PRO UNINSTALLER      
echo ================================================
echo.

set /p confirm="Are you sure you want to uninstall Downloads Organizer Pro? (y/N): "
if /i "%confirm%" neq "y" (
    echo Uninstall cancelled.
    exit /b 0
)

:: 1. Set Paths
set "INSTALL_DIR=%USERPROFILE%\.downloads-organizer"
set "BIN_FILE=%LOCALAPPDATA%\bin\organize.bat"
set "CONFIG_DIR=%USERPROFILE%\.config\downloads-organizer"

:: 2. Remove binary
printf "  > Removing executable binary... "
if exist "%BIN_FILE%" (
    del "%BIN_FILE%"
    echo DONE
) else (
    echo NOT FOUND
)

:: 3. Remove installation directory
printf "  > Removing source files & environment... "
if exist "%INSTALL_DIR%" (
    rmdir /s /q "%INSTALL_DIR%"
    echo DONE
) else (
    echo NOT FOUND
)

:: 4. Ask to remove configuration
echo.
set /p rm_config="Do you also want to remove your configuration and history? (y/N): "
if /i "%rm_config%" == "y" (
    printf "  > Removing configuration... "
    if exist "%CONFIG_DIR%" (
        rmdir /s /q "%CONFIG_DIR%"
        echo DONE
    ) else (
        echo NOT FOUND
    )
)

echo.
echo ------------------------------------------------
echo        UNINSTALLATION COMPLETED SUCCESSFULLY!   
echo ------------------------------------------------
echo Thanks for using Downloads Organizer Pro.
echo.
pause
