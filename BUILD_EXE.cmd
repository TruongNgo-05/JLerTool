@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run RUN.cmd first, then close the application.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt pyinstaller "sounddevice>=0.4.6,<0.6" || goto fail
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onedir --windowed --collect-all tkinterdnd2 --collect-all sounddevice --collect-all _sounddevice_data --name JLer_Toolbox app.py || goto fail
echo Output: dist\JLer_Toolbox\JLer_Toolbox.exe
pause
exit /b 0
:fail
pause
exit /b 1
