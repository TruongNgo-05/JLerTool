@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Hay chay RUN.cmd truoc, sau do dong Toolbox.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -m pip install "sounddevice>=0.4.6,<0.6" || goto fail
 echo Da cai thu vien microphone. Mo lai Toolbox.
 pause
 exit /b 0
:fail
 echo Cai dat that bai. Kiem tra Python va ket noi mang.
 pause
 exit /b 1
