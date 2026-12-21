@echo off
chcp 936 >nul
setlocal enabledelayedexpansion
set PYTHONIOENCODING=gbk
cd /d "%~dp0"
title 诗词总集 · 离线查询服务

echo ============================================================
echo   诗词总集 · 离线查询（chinese-poetry）
echo ============================================================
echo.

rem ---------- 1. 查找 Python ----------
set "PY="
python --version >nul 2>nul
if not errorlevel 1 (
    set "PY=python"
) else (
    py -3 --version >nul 2>nul
    if not errorlevel 1 (
        set "PY=py -3"
    )
)
if "%PY%"=="" (
    echo [错误] 未检测到 Python。
    echo        请先安装 Python 3.8 及以上版本：https://www.python.org/downloads/
    echo        安装时请勾选 "Add Python to PATH"。
    echo.
    pause
    exit /b 1
)
for /f "delims=" %%v in ('%PY% -c "import sys;print(sys.version.split()[0])"') do set "PYVER=%%v"
echo [1/3] Python 环境正常：%PYVER%

rem ---------- 2. 检查 / 构建索引 ----------
if exist "poetry.db" (
    echo [2/3] 已检测到索引文件 poetry.db，跳过构建。
) else (
    echo [2/3] 未检测到索引文件，开始构建索引……
    echo       首次构建需读取全部数据集，约 1-3 分钟，请耐心等待进度输出。
    echo.
    %PY% -u build_index.py
    if errorlevel 1 (
        echo.
        echo [错误] 索引构建失败，请查看上方错误信息。
        echo        若数据集不在默认路径 D:\ProgramData\chinese-poetry，
        echo        请先执行：%PY% build_index.py --data-root "你的数据集目录"
        echo.
        pause
        exit /b 1
    )
    if not exist "poetry.db" (
        echo [错误] 索引文件未生成。
        pause
        exit /b 1
    )
)

rem ---------- 3. 启动服务并打开浏览器 ----------
echo [3/3] 正在启动本地 Web 服务……
echo.
%PY% server.py
echo.
echo 服务已退出。
pause
