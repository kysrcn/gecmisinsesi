@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Gecmisin Sesi

if not exist "windows_start.py" goto missing
if not exist "requirements.txt" goto missing

py -3.12 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto py312
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto py3
python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto python

echo Python bulunamadi veya surumu eski.
echo Once Python 3.12 kurun. Kurulumda Add Python to PATH secenegini isaretleyin.
echo Indirme: https://www.python.org/downloads/windows/
start "" "https://www.python.org/downloads/windows/"
pause
exit /b 1

:py312
py -3.12 "windows_start.py"
goto done
:py3
py -3 "windows_start.py"
goto done
:python
python "windows_start.py"
goto done

:missing
echo Proje dosyalari eksik. ZIP dosyasina sag tiklayip Tumunu ayikla secenegini kullanin.
echo Bu dosyayi proje klasorunden tek basina tasimayin.
pause
exit /b 1

:done
if errorlevel 1 (
    echo.
    echo Uygulama acilamadi. Yukaridaki hata mesajini kontrol edin.
    pause
    exit /b 1
)
endlocal
