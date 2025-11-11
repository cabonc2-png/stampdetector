"""
Module utilitaire avec fonctions diverses.
"""

import os
import sys
from pathlib import Path
from typing import List, Optional
from datetime import datetime


def ensure_directory(path: str) -> Path:
    """
    Crée un dossier s'il n'existe pas.

    Args:
        path: Chemin du dossier

    Returns:
        Objet Path du dossier
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def get_timestamp() -> str:
    """
    Retourne un timestamp formaté pour les noms de fichiers.

    Returns:
        Timestamp au format YYYYMMDD_HHMMSS
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def format_file_size(size_bytes: int) -> str:
    """
    Formate une taille de fichier en unité lisible.

    Args:
        size_bytes: Taille en bytes

    Returns:
        Chaîne formatée (ex: "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def get_image_info(filepath: str) -> dict:
    """
    Obtient les informations sur une image.

    Args:
        filepath: Chemin du fichier

    Returns:
        Dictionnaire avec les informations
    """
    import cv2

    img = cv2.imread(filepath)

    if img is None:
        return {}

    file_path = Path(filepath)

    info = {
        'filename': file_path.name,
        'path': str(file_path.absolute()),
        'width': img.shape[1],
        'height': img.shape[0],
        'channels': img.shape[2] if len(img.shape) > 2 else 1,
        'size_bytes': file_path.stat().st_size,
        'size_formatted': format_file_size(file_path.stat().st_size)
    }

    return info


def print_banner(text: str):
    """
    Affiche un texte sous forme de bannière.

    Args:
        text: Texte à afficher
    """
    width = max(len(text) + 4, 50)
    print("\n" + "=" * width)
    print(f"  {text}")
    print("=" * width + "\n")


def print_progress(current: int, total: int, prefix: str = "Progress"):
    """
    Affiche une barre de progression simple.

    Args:
        current: Valeur actuelle
        total: Valeur totale
        prefix: Texte de préfixe
    """
    percent = (current / total * 100) if total > 0 else 0
    bar_length = 30
    filled = int(bar_length * current / total) if total > 0 else 0

    bar = "█" * filled + "░" * (bar_length - filled)

    print(f"\r{prefix}: [{bar}] {percent:.1f}% ({current}/{total})", end="", flush=True)

    if current >= total:
        print()


def select_from_list(items: List[str], prompt: str = "Select an option") -> Optional[int]:
    """
    Affiche une liste et demande à l'utilisateur de sélectionner.

    Args:
        items: Liste d'éléments
        prompt: Message d'invite

    Returns:
        Index sélectionné ou None si annulé
    """
    if not items:
        print("No items to select from")
        return None

    print(f"\n{prompt}:")
    for i, item in enumerate(items):
        print(f"  {i}: {item}")

    while True:
        try:
            choice = input(f"\nEnter number (0-{len(items)-1}, or 'q' to quit): ").strip()

            if choice.lower() == 'q':
                return None

            index = int(choice)

            if 0 <= index < len(items):
                return index
            else:
                print(f"Invalid choice. Please enter a number between 0 and {len(items)-1}")

        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nCancelled")
            return None


def confirm(message: str, default: bool = True) -> bool:
    """
    Demande une confirmation à l'utilisateur.

    Args:
        message: Message de confirmation
        default: Valeur par défaut

    Returns:
        True si confirmé
    """
    options = "[Y/n]" if default else "[y/N]"

    try:
        response = input(f"{message} {options}: ").strip().lower()

        if not response:
            return default

        return response in ['y', 'yes', 'oui']

    except KeyboardInterrupt:
        print("\nCancelled")
        return False


def clear_screen():
    """Efface l'écran du terminal."""
    os.system('cls' if sys.platform == 'win32' else 'clear')


def validate_dpi(dpi: int, valid_values: List[int] = [150, 300, 600, 1200]) -> bool:
    """
    Valide une valeur de DPI.

    Args:
        dpi: Valeur à valider
        valid_values: Liste des valeurs valides

    Returns:
        True si valide
    """
    return dpi in valid_values


def mm_to_pixels(mm: float, dpi: int) -> int:
    """
    Convertit des millimètres en pixels.

    Args:
        mm: Valeur en millimètres
        dpi: Résolution en DPI

    Returns:
        Valeur en pixels
    """
    MM_TO_INCHES = 1 / 25.4
    inches = mm * MM_TO_INCHES
    pixels = int(inches * dpi)
    return pixels


def pixels_to_mm(pixels: int, dpi: int) -> float:
    """
    Convertit des pixels en millimètres.

    Args:
        pixels: Valeur en pixels
        dpi: Résolution en DPI

    Returns:
        Valeur en millimètres
    """
    INCHES_TO_MM = 25.4
    inches = pixels / dpi
    mm = inches * INCHES_TO_MM
    return mm


if __name__ == "__main__":
    # Tests
    print_banner("StampDetector-NG Utilities")

    print("\nTimestamp:", get_timestamp())
    print("File size format:", format_file_size(1536000))

    print("\nDPI validation:")
    print("  300 DPI:", validate_dpi(300))
    print("  400 DPI:", validate_dpi(400))

    print("\nConversions:")
    print("  1mm @ 300 DPI =", mm_to_pixels(1.0, 300), "pixels")
    print("  12 pixels @ 300 DPI =", f"{pixels_to_mm(12, 300):.2f}", "mm")
