REM deletel all p
taskkill /FI "WindowTitle eq FineTek" /T /F
taskkill /f /im python.exe

REM setting Python venv execute path
SET venv="C:\ITRI\APPL\FineTek\venv\Scripts\python.exe"
C:\ITRI\APPL\FineTek\venv\Scripts
REM setting execute folde path
SET exe_dir="C:\ITRI\APPL\FineTek"

REM run process
cd %exe_dir%
@echo off
REM waittign 1 second
timeout /T 1 /nobreak
start /min "FineTek" %venv% Main.py 
