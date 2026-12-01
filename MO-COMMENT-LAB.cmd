@echo off
cd /d "%~dp0"
rem Co ban build (CommentLab.exe) thi mo ban do.
if exist "%~dp0CommentLab.exe" (
  start "" "%~dp0CommentLab.exe"
  exit /b 0
)

rem Khong co EXE (vd. vua clone tu git): chay tu source. Can chay cai-dat.bat truoc.
set "PY="
python -c "import sys;sys.exit(sys.version_info<(3,12))" >nul 2>&1 && set "PY=python"
if not defined PY py -3.12 -c "" >nul 2>&1 && set "PY=py -3.12"
if not defined PY (
  echo Chua co Python 3.12. Chay cai-dat.bat truoc.
  pause
  exit /b 1
)
%PY% -c "import requests, dotenv" >nul 2>&1 || (
  echo Chua cai thu vien. Chay cai-dat.bat truoc.
  pause
  exit /b 1
)

rem CommentLab dang chay san thi chi mo lai trinh duyet.
%PY% -c "import urllib.request as u,webbrowser as w;u.urlopen('http://127.0.0.1:8790/',timeout=2);w.open('http://127.0.0.1:8790/')" >nul 2>&1 && exit /b 0

echo Dang mo CommentLab ... (dong cua so nay de tat)
%PY% -m scripts.lab_server --open
pause
