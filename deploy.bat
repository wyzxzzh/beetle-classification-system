@echo off
chcp 65001 >nul
echo ========================================
echo   Beetle Classification System - Deploy Script
echo ========================================
echo.

echo [1/4] Checking Git environment...
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Git not found
    echo Please install Git first
    echo Download: https://git-scm.com/downloads
    pause
    exit /b 1
)

echo Git is installed
echo.

echo [2/4] Initializing Git repository...
if not exist .git (
    git init
    echo Git repository initialized
) else (
    echo Git repository already exists
)

echo.
echo [3/4] Adding and committing files...
git add .
git commit -m "Initial commit: Beetle Classification System"

echo.
echo [4/4] Ready to push to GitHub...
echo.
echo ========================================
echo   Next Steps:
echo ========================================
echo.
echo 1. Create a new repository on GitHub:
echo    https://github.com/new
echo.
echo 2. Copy your repository URL, for example:
echo    https://github.com/your-username/beetle-classification-system.git
echo.
echo 3. Run these commands to push code:
echo    git remote add origin https://github.com/your-username/beetle-classification-system.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo 4. Deploy to Streamlit Cloud:
echo    https://share.streamlit.io
echo.
echo ========================================
echo.

pause
