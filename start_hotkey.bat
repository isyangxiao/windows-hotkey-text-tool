@echo off
setlocal

set "BASE=%~dp0"
set "RUNNER=%BASE%python\run_python.py"
set "SCRIPT=%BASE%hotkey_printer.py"
set "PYW=%BASE%python\pythonw.exe"
set "PY=%BASE%python\python.exe"

if not exist "%RUNNER%" (
    echo 未找到运行器文件: %RUNNER%
    echo 按下任意键关闭窗口...
    pause >nul
    exit /b 1
)

if not exist "%SCRIPT%" (
    echo 未找到目标脚本: %SCRIPT%
    echo 按下任意键关闭窗口...
    pause >nul
    exit /b 1
)

if exist "%PYW%" (
    start "" "%PYW%" "%RUNNER%" "%SCRIPT%"
    echo 已使用便携 pythonw.exe 启动。
    echo 按下任意键关闭窗口...
    pause >nul
    exit /b 0
)

if exist "%PY%" (
    start "" "%PY%" "%RUNNER%" "%SCRIPT%"
    echo 已使用便携 python.exe 启动。
    echo 按下任意键关闭窗口...
    pause >nul
    exit /b 0
)

echo 未找到便携 Python 解释器：
echo %PYW%
echo %PY%
echo.
echo 请把官方 embeddable Python 解压到 python 目录下。
echo 按下任意键关闭窗口...
pause >nul
exit /b 1
