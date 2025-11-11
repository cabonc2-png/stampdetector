# StampDetector-NG

Application Python pour scanner, détecter, découper et compresser automatiquement des timbres-poste.

## Fonctionnalités

1. **Scanner** : Acquisition d'images avec choix du scanner et configuration des DPI (150/300/600/1200)
2. **Détection automatique** : Détection de tous les timbres présents sur une image
3. **Découpe intelligente** : Création d'un fichier PNG par timbre avec marge de 1mm
4. **Compression optimisée** : Optimisation des PNG pour un maximum de 10 Mo sans perte visible

## Prérequis

- Python 3.11
- Windows 10/11
- Scanner compatible WIA ou TWAIN

## Installation

1. Cloner le repository :
```bash
git clone <repository-url>
cd stampdetector-ng
```

2. Créer un environnement virtuel :
```bash
python -m venv venv
venv\Scripts\activate
```

3. Installer les dépendances :
```bash
pip install -r requirements.txt
```

4. Pour le support scanner sur Windows, décommenter dans `requirements.txt` :
   - `pywin32` pour WIA (Windows Image Acquisition)
   - ou `python-twain` pour le protocole TWAIN

## Utilisation

### Mode interactif

```bash
python main.py
```

Le programme vous guidera à travers les étapes :
1. Sélection du scanner
2. Choix de la résolution (DPI)
3. Scan de l'image
4. Détection automatique des timbres
5. Découpe et sauvegarde
6. Compression des fichiers

### Mode ligne de commande

```bash
# Scanner une image
python main.py --scan --dpi 300 --output scans/scan_001.png

# Traiter une image existante
python main.py --input scans/scan_001.png --output output/

# Spécifier la marge de découpe (en mm)
python main.py --input scan.png --margin 1.0

# Définir la taille maximale des fichiers (en Mo)
python main.py --input scan.png --max-size 10
```

## Architecture du projet

```
stampdetector-ng/
├── src/
│   ├── __init__.py
│   ├── scanner.py          # Gestion du scanner et acquisition
│   ├── detector.py         # Détection des timbres
│   ├── cropper.py          # Découpe des timbres
│   ├── compressor.py       # Compression des images
│   └── utils.py            # Fonctions utilitaires
├── tests/                  # Tests unitaires
├── output/                 # Images traitées (auto-généré)
├── main.py                 # Point d'entrée principal
├── requirements.txt        # Dépendances
├── .gitignore             # Fichiers à ignorer
└── README.md              # Ce fichier
```

## Détails techniques

### Détection des timbres

L'algorithme de détection utilise :
- Conversion en niveaux de gris
- Détection de contours (Canny)
- Recherche de contours rectangulaires
- Filtrage par taille minimale/maximale

### Découpe

- Marge configurable autour de chaque timbre (défaut : 1mm)
- Calcul automatique en pixels selon les DPI
- Nommage séquentiel des fichiers : `stamp_001.png`, `stamp_002.png`, etc.

### Compression

- Optimisation PNG sans perte
- Réduction de la taille cible : 10 Mo max
- Préservation de la qualité visuelle
- Support de la compression adaptative si nécessaire

## Configuration du scanner

### Windows WIA
```python
# Les scanners sont automatiquement détectés
# Sélectionnez dans la liste proposée
```

### TWAIN
```python
# Compatible avec la plupart des scanners professionnels
# Configuration via l'interface TWAIN standard
```

## Résolutions recommandées

- **150 DPI** : Prévisualisation rapide
- **300 DPI** : Usage standard, bon compromis qualité/taille
- **600 DPI** : Haute qualité, timbres détaillés
- **1200 DPI** : Très haute qualité, analyse professionnelle

## Dépannage

### Le scanner n'est pas détecté
- Vérifier que le scanner est allumé et connecté
- Installer les pilotes du fabricant
- Vérifier que WIA est activé dans Windows

### La détection ne trouve pas tous les timbres
- Augmenter la résolution de scan
- Vérifier l'éclairage et le contraste
- Ajuster les paramètres de détection dans `src/detector.py`

### Les fichiers sont trop volumineux
- Réduire la résolution de scan
- Ajuster le niveau de compression dans `src/compressor.py`

## Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :
- Signaler des bugs
- Proposer de nouvelles fonctionnalités
- Soumettre des pull requests

## Licence

À définir

## Auteur

StampDetector-NG - 2025
