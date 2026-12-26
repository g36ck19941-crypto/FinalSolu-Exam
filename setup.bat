@echo off
chcp 65001 >nul
echo 正在自动识别当前目录绝对路径并更新三端配置...
python "%~dp0setup.py" %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [提示] 运行失败，请确认本机已安装 Python 3 并加入 PATH。
    pause
    exit /b %ERRORLEVEL%
)
echo.
echo 若需同时安装/同步到本机 Antigravity 全局插件目录，请运行：setup.bat --install-antigravity
pause
