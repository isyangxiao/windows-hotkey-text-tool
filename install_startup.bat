@echo off
setlocal

set "SRC=%~dp0start_hotkey_hidden.vbs"
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "DST=%STARTUP%\start_hotkey_hidden.vbs"

if not exist "%SRC%" (
    echo 启动脚本不存在: %SRC%
    echo 按下任意键关闭窗口...
    pause >nul
    exit /b 1
)

copy /Y "%SRC%" "%DST%" >nul
if errorlevel 1 (
    echo 写入启动目录失败，请以当前用户身份重试。
    echo 按下任意键关闭窗口...
    pause >nul
    exit /b 1
)

echo 已写入开机启动: %DST%
echo 按下任意键关闭窗口...
pause >nul
exit /b 0
