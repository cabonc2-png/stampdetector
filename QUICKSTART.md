# 🚀 Guide de Démarrage Rapide - StampDetector-NG

## Installation en 3 clics

### 1️⃣ Téléchargez le projet
```bash
git clone <repository-url>
cd stampdetector
```

### 2️⃣ Double-cliquez sur `install.bat`
Attendez que l'installation se termine (2-3 minutes).

### 3️⃣ Double-cliquez sur `launch.bat`
L'application se lance !

---

## Première utilisation

### Option A : Avec un scanner

1. Lancez `launch.bat`
2. Choisissez l'option **1** (Scanner une nouvelle image)
3. Sélectionnez votre scanner
4. Choisissez la résolution (300 DPI recommandé)
5. Lancez le scan
6. L'application détecte et découpe automatiquement les timbres
7. Les fichiers sont sauvegardés dans le dossier `output/`

### Option B : Avec une image existante

1. Lancez `launch.bat`
2. Choisissez l'option **2** (Utiliser une image existante)
3. Entrez le chemin de votre image (ex: `C:\Photos\timbres.jpg`)
4. Indiquez les DPI (300 par défaut)
5. L'application détecte et découpe automatiquement les timbres
6. Les fichiers sont sauvegardés dans le dossier `output/`

---

## Mode ligne de commande

### Traiter une image rapidement
```bash
python main.py --input mon_image.jpg --output mes_timbres --compress
```

### Scanner directement
```bash
python main.py --scan --dpi 300
```

### Voir toutes les options
```bash
python main.py --help
```

---

## Où trouver les résultats ?

Les timbres découpés sont dans le dossier **`output/`** :
```
output/
├── stamp_001.png
├── stamp_002.png
├── stamp_003.png
└── ...
```

---

## Problèmes courants

### ❌ "Python n'est pas reconnu"
→ Installez Python 3.11 : https://www.python.org/downloads/
→ **Important** : Cochez "Add Python to PATH" lors de l'installation

### ❌ "Aucun scanner trouvé"
→ Utilisez l'option 2 (image existante) pour tester sans scanner
→ Ou installez le support scanner : voir README.md section "Support scanner"

### ❌ "Aucun timbre détecté"
→ Utilisez une image de meilleure qualité
→ Augmentez la résolution (600 DPI)
→ Assurez-vous que les timbres sont bien visibles sur fond contrasté

---

## Résolutions recommandées

| DPI  | Utilisation                    | Temps de scan |
|------|--------------------------------|---------------|
| 150  | Prévisualisation rapide        | 10-20 sec     |
| 300  | **Usage standard** ⭐          | 30-60 sec     |
| 600  | Haute qualité                  | 1-2 min       |
| 1200 | Très haute qualité (archives)  | 3-5 min       |

---

## Support

Pour plus d'informations, consultez le **README.md** complet.

Des questions ? Ouvrez une issue sur GitHub !
