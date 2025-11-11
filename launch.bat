@echo off
REM ==================================================
REM  StampDetector-NG - Lancement
REM ==================================================

echo.
echo ====================================================
echo   StampDetector-NG
echo ====================================================
echo.

REM Vérifier que l'environnement virtuel existe
if not exist venv (
    echo ERREUR: Environnement virtuel non trouve
    echo.
    echo Veuillez d'abord executer: install.bat
    echo.
    pause
    exit /b 1
)

REM Activer l'environnement virtuel
call venv\Scripts\activate.bat

REM Vérifier que les dépendances sont installées
python -c "import cv2" >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Les dependances ne sont pas installees
    echo.
    echo Veuillez executer: install.bat
    echo.
    pause
    exit /b 1
)

REM Lancer l'application en mode interactif
echo Lancement de StampDetector-NG...
echo.
python main.py

REM Si l'application se termine avec une erreur
if errorlevel 1 (
    echo.
    echo ====================================================
    echo Une erreur s'est produite
    echo ====================================================
    echo.
)

echo.
pause
