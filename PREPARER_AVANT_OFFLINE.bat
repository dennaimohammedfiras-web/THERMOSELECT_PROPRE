@echo off
cd /d "%~dp0"
title Preparation THERMOSELECT - necessite Internet
echo ==================================================
echo PREPARATION DE THERMOSELECT POUR UTILISATION OFFLINE
echo Cette operation est a faire UNE SEULE FOIS avec Internet.
echo ==================================================
where py >nul 2>nul
if errorlevel 1 (
  echo ERREUR : Python n'est pas installe ou le lanceur py est introuvable.
  echo Installez Python 3.11 ou 3.12 depuis python.org.
  echo Pendant l'installation, cochez "Add Python to PATH".
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creation de l'environnement Python...
  py -3 -m venv .venv
  if errorlevel 1 goto erreur
)
echo [2/3] Installation des bibliotheques (connexion Internet requise)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto erreur
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto erreur
echo [3/3] Verification de Streamlit et Pandas...
".venv\Scripts\python.exe" -c "import streamlit,pandas; print('Streamlit',streamlit.__version__,'| Pandas',pandas.__version__)"
if errorlevel 1 goto erreur
echo.
echo SUCCES : THERMOSELECT est prepare pour fonctionner sans Internet.
echo Gardez le dossier complet, notamment le dossier .venv.
echo Vous pourrez ensuite couper Internet et lancer LANCER_THERMOSELECT.bat.
pause
exit /b 0
:erreur
echo.
echo ECHEC DE PREPARATION. Verifiez la connexion Internet et Python.
pause
exit /b 1
