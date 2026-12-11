@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto check
py -3.12 -m venv .venv 2>nul && goto check
py -3.11 -m venv .venv 2>nul && goto check
py -3.10 -m venv .venv 2>nul && goto check
py -3 -m venv .venv 2>nul && goto check
python -m venv .venv || goto fail
:check
".venv\Scripts\python.exe" -c "import sys; print(sys.version); sys.exit(0 if sys.version_info >= (3,8) else 1)" || goto fail
".venv\Scripts\python.exe" -c "import docx,fitz,openpyxl,PIL,tkinter" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail

)
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Khoi dong that bai. Python 3.12 duoc khuyen nghi. Xem thong bao loi o tren.
pause
exit /b 1
