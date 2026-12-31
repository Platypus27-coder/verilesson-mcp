@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_judge_demo.ps1" %*
exit /b %errorlevel%
