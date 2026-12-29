@echo off
setlocal
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" (
  py -3 -m venv backend\.venv
  if errorlevel 1 goto :error
  "backend\.venv\Scripts\python.exe" -m pip install -r backend\requirements.txt
  if errorlevel 1 goto :error
)
if not exist "frontend\node_modules" (
  call npm.cmd ci --prefix frontend
  if errorlevel 1 goto :error
)
"backend\.venv\Scripts\python.exe" scripts\start.py %*
if errorlevel 1 goto :error
exit /b 0
:error
echo Falha ao iniciar. Consulte a mensagem acima e o README.
exit /b 1
