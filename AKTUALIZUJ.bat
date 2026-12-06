@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Portfolio panel

set PY=
where py >nul 2>nul
if not errorlevel 1 set PY=py
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 set PY=python
)
if not defined PY (
  echo Python nie je nainstalovany.
  echo Stiahni ho z https://www.python.org/downloads/ a pri instalacii zaskrtni "Add python.exe to PATH".
  goto koniec
)

%PY% -c "import openpyxl" >nul 2>nul
if errorlevel 1 (
  echo Instalujem kniznicu openpyxl ^(potrebna pre Excel vystup^)...
  %PY% -m pip install --user --quiet openpyxl
)

rem Stiahne nove data z T212, prepocita prehlad a spusti panel (tlacidlo "Obnovit data" v prehlade).
rem Okno nechaj otvorene, kym panel pouzivas. Zavretim okna sa panel vypne.
%PY% program\panel.py

:koniec
echo.
pause
