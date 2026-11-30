
@echo off
title pdftoimg - Build

echo.
echo =====================================
echo       pdftoimg v1.0 Windows Builder
echo =====================================
echo.

if not exist .venv (
    echo Creating Python virtual environment...
    python -m venv .venv
)

echo.
echo Installing dependencies...

.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto error

.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error

echo.
echo Creating application icon...

.venv\Scripts\python.exe make_icon.py
if errorlevel 1 goto error

echo.
echo Building pdftoimg.exe...

.venv\Scripts\pyinstaller.exe ^
    --clean ^
    --onefile ^
    --windowed ^
    --name pdftoimg ^
    --collect-all img2pdf ^
    --icon=pdftoimg.ico ^
    --add-data "pdftoimg.ico;." ^
    pdftoimg.py

if errorlevel 1 goto error

echo.
echo =====================================
echo BUILD COMPLETED SUCCESSFULLY
echo =====================================
echo.
echo Executable:
echo dist\pdftoimg.exe
echo.
pause
exit /b 0

:error
echo.
echo BUILD FAILED!
echo Please check the error messages above.
pause
exit /b 1
