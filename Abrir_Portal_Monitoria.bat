@echo off
chcp 65001 >nul
title Portal de Monitoria Cajuí QA (http://127.0.0.1:8500)
echo Encerrando versao anterior na porta 8500 (se houver)...
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8500 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }"
timeout /t 1 /nobreak >nul
echo Iniciando o Portal de Monitoria Cajuí QA atualizado...
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8500"
"C:\Users\jesic\AppData\Local\Programs\Python\Python312\python.exe" "%~dp0cajui_fibra_fase1\cx-quality-analytics\src\portal_monitoria_app.py"
pause
