@echo off
REM ==================================================
REM  StampDetector-NG - Installation automatique
REM ==================================================

echo.
echo ====================================================
echo   StampDetector-NG - Installation
echo ====================================================
echo.

REM Vérifier que Python est installé
echo [1/5] Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installe ou pas dans le PATH
    echo.
    echo Telechargez Python 3.11 depuis: https://www.python.org/downloads/
    echo IMPORTANT: Cochez "Add Python to PATH" lors de l'installation
    pause
    exit /b 1
)

python --version
echo.

REM Créer l'environnement virtuel
echo [2/5] Creation de l'environnement virtuel...
if exist venv (
    echo L'environnement virtuel existe deja, suppression...
    rmdir /s /q venv
)

python -m venv venv
if errorlevel 1 (
    echo ERREUR: Impossible de creer l'environnement virtuel
    pause
    exit /b 1
)
echo OK - Environnement virtuel cree
echo.

REM Activer l'environnement virtuel
echo [3/5] Activation de l'environnement virtuel...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERREUR: Impossible d'activer l'environnement virtuel
    pause
    exit /b 1
)
echo OK - Environnement virtuel active
echo.

REM Mettre à jour pip
echo [4/5] Mise a jour de pip...
python -m pip install --upgrade pip --quiet
echo OK - pip mis a jour
echo.

REM Installer les dépendances
echo [5/5] Installation des dependances...
echo Cela peut prendre quelques minutes...
echo.

pip install opencv-python numpy Pillow tqdm colorama --quiet
if errorlevel 1 (
    echo ERREUR: Probleme lors de l'installation des dependances
    pause
    exit /b 1
)

echo.
echo ====================================================
echo   Installation terminee avec succes !
echo ====================================================
echo.
echo Modules installes:
pip list | findstr /I "opencv numpy pillow tqdm colorama"
echo.
echo ====================================================
echo   SUPPORT SCANNER (OPTIONNEL)
echo ====================================================
echo.
echo Pour utiliser un scanner, installez l'une de ces options:
echo.
echo   Option 1 - WIA (recommande):
echo   venv\Scripts\activate
echo   pip install pywin32
echo.
echo   Option 2 - TWAIN:
echo   venv\Scripts\activate
echo   pip install python-twain
echo.
echo ====================================================
echo   LANCEMENT
echo ====================================================
echo.
echo Double-cliquez sur: launch.bat
echo Ou lancez: python main.py
echo.

pause
