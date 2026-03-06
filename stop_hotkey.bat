@echo off
setlocal EnableExtensions
taskkill /F /IM pythonw.exe >nul 2>&1
taskkill /F /IM python.exe >nul 2>&1
taskkill /F /IM pyw.exe >nul 2>&1
taskkill /F /IM py.exe >nul 2>&1
exit /b 0
