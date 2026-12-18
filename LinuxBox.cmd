@echo off
setlocal
set "LINUXBOX_SOURCE=%~f1"
set "WSLENV=LINUXBOX_SOURCE/p"
wsl.exe -d Debian -u root --cd "%~dp0." --exec /bin/bash ./launch.sh %2
set "rc=%errorlevel%"
if not "%rc%"=="0" pause
exit /b %rc%
