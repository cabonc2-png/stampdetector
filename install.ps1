# ==================================================
#  StampDetector-NG - Installation PowerShell
# ==================================================

Write-Host ""
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  StampDetector-NG - Installation" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""

# Vérifier que Python est installé
Write-Host "[1/5] Vérification de Python..." -ForegroundColor Yellow

try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ ERREUR: Python n'est pas installé ou pas dans le PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Téléchargez Python 3.11 depuis: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "IMPORTANT: Cochez 'Add Python to PATH' lors de l'installation" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Appuyez sur Entrée pour quitter"
    exit 1
}

Write-Host ""

# Créer l'environnement virtuel
Write-Host "[2/5] Création de l'environnement virtuel..." -ForegroundColor Yellow

if (Test-Path "venv") {
    Write-Host "  L'environnement virtuel existe déjà, suppression..." -ForegroundColor Gray
    Remove-Item -Recurse -Force venv
}

python -m venv venv

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ ERREUR: Impossible de créer l'environnement virtuel" -ForegroundColor Red
    Read-Host "Appuyez sur Entrée pour quitter"
    exit 1
}

Write-Host "✓ Environnement virtuel créé" -ForegroundColor Green
Write-Host ""

# Activer l'environnement virtuel
Write-Host "[3/5] Activation de l'environnement virtuel..." -ForegroundColor Yellow

& "venv\Scripts\Activate.ps1"

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ ERREUR: Impossible d'activer l'environnement virtuel" -ForegroundColor Red
    Write-Host ""
    Write-Host "Si vous avez une erreur de stratégie d'exécution, exécutez:" -ForegroundColor Yellow
    Write-Host "Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Puis relancez install.ps1" -ForegroundColor Yellow
    Read-Host "Appuyez sur Entrée pour quitter"
    exit 1
}

Write-Host "✓ Environnement virtuel activé" -ForegroundColor Green
Write-Host ""

# Mettre à jour pip
Write-Host "[4/5] Mise à jour de pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
Write-Host "✓ pip mis à jour" -ForegroundColor Green
Write-Host ""

# Installer les dépendances
Write-Host "[5/5] Installation des dépendances..." -ForegroundColor Yellow
Write-Host "  Cela peut prendre quelques minutes..." -ForegroundColor Gray
Write-Host ""

$packages = @("opencv-python", "numpy", "Pillow", "tqdm", "colorama")

foreach ($package in $packages) {
    Write-Host "  • Installation de $package..." -ForegroundColor Gray
    pip install $package --quiet
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  ✗ Erreur lors de l'installation de $package" -ForegroundColor Red
    } else {
        Write-Host "  ✓ $package installé" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "====================================================" -ForegroundColor Green
Write-Host "  Installation terminée avec succès !" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Green
Write-Host ""

Write-Host "Modules installés:" -ForegroundColor Cyan
pip list | Select-String -Pattern "opencv|numpy|pillow|tqdm|colorama"

Write-Host ""
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  SUPPORT SCANNER (OPTIONNEL)" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Pour utiliser un scanner, installez l'une de ces options:" -ForegroundColor Yellow
Write-Host ""
Write-Host "  Option 1 - WIA (recommandé):" -ForegroundColor White
Write-Host "  venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "  pip install pywin32" -ForegroundColor Gray
Write-Host ""
Write-Host "  Option 2 - TWAIN:" -ForegroundColor White
Write-Host "  venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "  pip install python-twain" -ForegroundColor Gray
Write-Host ""

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  LANCEMENT" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Double-cliquez sur: launch.bat" -ForegroundColor White
Write-Host "Ou lancez: python main.py" -ForegroundColor White
Write-Host ""

Read-Host "Appuyez sur Entrée pour quitter"
