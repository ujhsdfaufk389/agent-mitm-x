@echo off
setlocal
title Agent-MITM-X Windows Builder

echo [1/4] Creating Python environment...
py -3 -m venv .venv
if errorlevel 1 goto :error

call .venv\Scripts\activate.bat
echo [2/4] Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto :error

echo [3/4] Building frontend...
call npm ci --prefix frontend
if errorlevel 1 goto :error
call npm run build --prefix frontend
if errorlevel 1 goto :error

echo [4/4] Building one-click executable...
pyinstaller --noconfirm --clean Agent-MITM-X.spec
if errorlevel 1 goto :error

echo.
echo SUCCESS: dist\Agent-MITM-X.exe
echo Double-click the EXE to launch the dashboard in your browser.
pause
exit /b 0

:error
echo.
echo BUILD FAILED. Check the error above.
pause
exit /b 1

