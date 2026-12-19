@echo off
cd /d "%~dp0"
if exist "C:\Users\daniel\AppData\Local\Python\pythoncore-3.15-64\pythonw.exe" (
    start "" "C:\Users\daniel\AppData\Local\Python\pythoncore-3.15-64\pythonw.exe" "%~dp0cockpitmaker2_app.py"
) else (
    start "" pythonw "%~dp0cockpitmaker2_app.py"
)
