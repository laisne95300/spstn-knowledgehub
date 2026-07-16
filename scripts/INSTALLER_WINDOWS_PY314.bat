@echo off
setlocal
cd /d "%~dp0\.."
echo =====================================================
echo  Installation SPSTN GED - Python 3.14
 echo =====================================================
py -3.14 --version >nul 2>&1 || (echo ERREUR: Python 3.14 introuvable.& pause & exit /b 1)
if exist .venv rmdir /s /q .venv
py -3.14 -m venv .venv || (echo ERREUR creation environnement.& pause & exit /b 1)
set PIP_CACHE_DIR=%CD%\.pip-cache
".venv\Scripts\python.exe" -m pip install --upgrade pip setuptools wheel --no-cache-dir || (pause & exit /b 1)
".venv\Scripts\python.exe" -m pip install -r requirements.txt --prefer-binary --no-cache-dir || (pause & exit /b 1)
".venv\Scripts\python.exe" -m pytest -q || (echo ERREUR: tests en echec.& pause & exit /b 1)
if not exist .env copy .env.example .env >nul
echo.
echo INSTALLATION REUSSIE.
echo Lancez scripts\DEMARRER_WINDOWS.bat
pause
