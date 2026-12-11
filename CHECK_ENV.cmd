@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Run RUN.cmd first & pause & exit /b 1)
".venv\Scripts\python.exe" -c "import sys,tkinter,docx,fitz,openpyxl,PIL; print(sys.version); print('Core modules OK')"
where ffmpeg
where tesseract
where npm
where mvn
where docker
pause
