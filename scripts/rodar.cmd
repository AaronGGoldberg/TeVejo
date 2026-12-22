@echo off
rem Sobe o TeVejo no Windows. Uso: scripts\rodar.cmd [demo^|parar]
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0rodar.ps1" %*
exit /b %ERRORLEVEL%
