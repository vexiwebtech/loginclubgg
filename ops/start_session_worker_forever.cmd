@echo off
setlocal
cd /d "%~dp0.."
rem Minimize this console so it never covers ClubGG (breaks live view / capture).
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "ops\minimize_console.ps1"
rem Optional: start the live view server if it is installed (not part of this repo).
if exist "ops\start_liveview.ps1" powershell.exe -NoProfile -ExecutionPolicy Bypass -File "ops\start_liveview.ps1"
rem Single instance: stop any leftover worker chain before starting a new one.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "ops\stop_existing_worker.ps1"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "ops\watch_worker.ps1" -WorkerScript "session_flow\run_session_worker.py"
