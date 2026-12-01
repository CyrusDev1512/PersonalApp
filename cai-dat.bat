@echo off
rem Cai dat va mo CommentLab tren may moi. Can: Python 3.12+, Edge hoac trinh duyet bat ky.
cd /d "%~dp0"

set "PY="
python -c "import sys;sys.exit(sys.version_info<(3,12))" >nul 2>&1 && set "PY=python"
if not defined PY py -3.12 -c "" >nul 2>&1 && set "PY=py -3.12"
if not defined PY (
  echo Chua co Python 3.12. Tai tai https://www.python.org/downloads/
  echo Khi cai nho tick "Add python.exe to PATH", roi chay lai file nay.
  pause
  exit /b 1
)

echo [1/2] Cai thu vien ...
%PY% -m pip install --disable-pip-version-check requests python-dotenv || (pause & exit /b 1)

echo [2/2] Mo CommentLab ... (dong cua so nay de tat)
%PY% -m scripts.lab_server --open
pause
