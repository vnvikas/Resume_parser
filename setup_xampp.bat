@echo off
echo ========================================
echo  Resume Parser - XAMPP MySQL Setup
echo ========================================
echo.

echo Step 1: Checking Python installation...
python --version >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.8+
    pause
    exit /b 1
)
echo [OK] Python found
echo.

echo Step 2: Installing Python packages...
echo This may take a few minutes...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install packages
    pause
    exit /b 1
)
echo [OK] Packages installed
echo.

echo Step 3: Downloading spaCy model...
python -m spacy download en_core_web_sm
echo [OK] spaCy model downloaded
echo.

echo Step 4: Creating uploads directory...
if not exist "uploads" mkdir uploads
echo [OK] Uploads directory created
echo.

echo Step 5: Setting up MySQL database...
echo.
echo Please open phpMyAdmin: http://localhost/phpmyadmin
echo Create a new database named: resume_parser
echo Character set: utf8mb4
echo Collation: utf8mb4_unicode_ci
echo.
echo Or run the SQL script in phpMyAdmin SQL tab:
echo ----------------------------------------
type setup_xampp_mysql.sql
echo ----------------------------------------
echo.

pause

echo.
echo Step 6: Starting application...
echo ========================================
echo  To start the application, run:
echo  python run.py
echo ========================================
echo.

pause