@echo off
setlocal
set "LINUXBOX_SOURCE=%~f1"
set "LINUXBOX_MODE=%~2"
set "LINUXBOX_EXPORT=%~3"
set "WSLENV=LINUXBOX_SOURCE/p:LINUXBOX_MODE:LINUXBOX_EXPORT"
wsl.exe -d Debian -u nobody --cd "%~dp0." --exec /usr/bin/python3 -I ./linuxbox.py
set "rc=%errorlevel%"
if not "%rc%"=="0" echo LinuxBox failed ^(exit %rc%^). Check the error above or run Setup.cmd doctor. 1>&2
exit /b %rc%
