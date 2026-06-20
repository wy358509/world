@echo off
chcp 65001 >nul
title 青溪镇仙侠世界模拟器 - Web版

echo.
echo ========================================
echo    青溪镇仙侠世界模拟器 - Web版
echo ========================================
echo.
echo 正在启动Web服务器...
echo.

cd /d "%~dp0"
python web\web_server.py

pause
