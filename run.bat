@echo off
echo ========================================
echo   甲壳虫分类教学系统 - 启动脚本
echo ========================================
echo.

echo [1/3] 检查 Python 环境...
python --version
if %errorlevel% neq 0 (
    echo 错误: 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

echo.
echo [2/3] 检查依赖包...
pip show streamlit >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装依赖包...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo 错误: 依赖包安装失败
        pause
        exit /b 1
    )
) else (
    echo 依赖包已安装
)

echo.
echo [3/3] 启动 Streamlit 应用...
echo.
echo 系统将在浏览器中自动打开
echo 按 Ctrl+C 停止运行
echo.
streamlit run app.py

pause
