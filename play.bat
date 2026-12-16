@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "UV_DIR=%~dp0.local\uv"
set "UV=uv"
where uv >nul 2>nul
if not errorlevel 1 goto run
set "UV=%UV_DIR%\uv.exe"
if exist "%UV%" goto run
echo Az uv letöltése ide: %UV_DIR%
set "UV_UNMANAGED_INSTALL=%UV_DIR%"
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
if errorlevel 1 goto failed
set "UV_UNMANAGED_INSTALL="
if not exist "%UV%" goto failed

:run
if not exist ".venv" echo Első indítás: a Python és a csomagok letöltése, ez eltarthat egy percig.
set "EXTRAS="
if defined STEAMWORKS_SDK if exist "%STEAMWORKS_SDK%" set "EXTRAS=--extra steam"
if exist "%USERPROFILE%\Downloads\steamworks_sdk_*.zip" set "EXTRAS=--extra steam"
"%UV%" run --no-dev --locked %EXTRAS% death-labyrinth %*
if errorlevel 1 goto failed
exit /b 0

:failed
echo A játék indítása nem sikerült.
pause
exit /b 1
