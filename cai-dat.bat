@echo off
rem Buoc 1 tren may moi: cai thu vien cho CommentLab. Chi can chay mot lan.
rem Sau do mo CommentLab bang MO-COMMENT-LAB.cmd.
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

echo Cai thu vien ...
%PY% -m pip install --disable-pip-version-check requests python-dotenv || (pause & exit /b 1)

echo.
echo XONG. Gio mo CommentLab bang file MO-COMMENT-LAB.cmd
pause
