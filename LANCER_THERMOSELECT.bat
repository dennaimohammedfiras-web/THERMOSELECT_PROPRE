@echo off
cd /d "%~dp0"
title THERMOSELECT
if not exist ".venv\Scripts\python.exe" goto pas_prepare
".venv\Scripts\python.exe" -c "import streamlit,pandas" >nul 2>nul
if errorlevel 1 goto pas_prepare
echo Demarrage de THERMOSELECT...
".venv\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 (
  echo.
  echo L'application s'est arretee avec une erreur.
  pause
)
exit /b 0
:pas_prepare
echo ==================================================
echo THERMOSELECT N'EST PAS ENCORE PREPARE POUR OFFLINE
echo ==================================================
echo.
echo Connectez temporairement cet ordinateur a Internet,
echo puis double-cliquez sur PREPARER_AVANT_OFFLINE.bat.
echo Une fois la preparation terminee, vous pourrez couper Internet.
echo Le lancement normal ne telecharge rien.
echo.
pause
exit /b 1
