@echo off
setlocal
set "profile=%~1"
if not defined profile set "profile=doctor"
set "WSLENV=profile"
where wsl.exe >nul 2>&1
if errorlevel 1 goto missing
wsl.exe -d Debian -u nobody --exec /bin/true
if errorlevel 1 goto missing
if /i "%profile%"=="doctor" (
  wsl.exe -d Debian -u nobody --cd "%~dp0." --exec /bin/bash ./setup.sh
) else (
  wsl.exe -d Debian -u root --cd "%~dp0." --exec /bin/bash ./setup.sh
)
exit /b %errorlevel%

:missing
echo Debian on WSL 2 is required. Run Setup.cmd install in an administrator terminal, restart and initialize Debian.
if /i not "%profile%"=="install" exit /b 1
wsl.exe --install -d Debian
exit /b %errorlevel%
