@echo off
setlocal
wsl.exe -d Debian -u nobody --cd "%~dp0.." --exec python3 -IB tests/test_linuxbox.py
exit /b %errorlevel%
