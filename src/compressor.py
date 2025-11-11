"""
Module de compression et optimisation des images PNG.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Optional
from PIL import Image
import io


class ImageCompressor:
    """Classe pour compresser et optimiser les images."""

    def __init__(self, max_size_mb: float = 10.0):
        """
        Initialise le compresseur d'images.

        Args:
            max_size_mb: Taille maximale cible en Mo
        """
        self.max_size_mb = max_size_mb
        self.max_size_bytes = int(max_size_mb * 1024 * 1024)

    def compress_file(self, filepath: str, output_path: Optional[str] = None) -> str:
        """
        Compresse un fichier image.

        Args:
            filepath: Chemin du fichier source
            output_path: Chemin de sortie (None = écrase le fichier source)

        Returns:
            Chemin du fichier compressé
        """
        if output_path is None:
            output_path = filepath

        # Charger l'image
        img = cv2.imread(filepath)

        if img is None:
            print(f"Error: Could not load '{filepath}'")
            return filepath

        # Obtenir la taille originale
        original_size = Path(filepath).stat().st_size

        print(f"Original: {original_size / 1024:.1f} KB")

        # Si déjà sous la limite, sauvegarder avec compression optimale
        if original_size <= self.max_size_bytes:
            self._save_optimized_png(img, output_path)
            compressed_size = Path(output_path).stat().st_size
            reduction = (1 - compressed_size / original_size) * 100
            print(f"Optimized: {compressed_size / 1024:.1f} KB (reduced {reduction:.1f}%)")
            return output_path

        # Sinon, réduire progressivement la qualité
        compressed_path = self._compress_to_target(img, output_path, original_size)

        final_size = Path(compressed_path).stat().st_size
        reduction = (1 - final_size / original_size) * 100

        print(f"Compressed: {final_size / 1024:.1f} KB (reduced {reduction:.1f}%)")

        return compressed_path

    def compress_files(self, filepaths: List[str], output_dir: Optional[str] = None) -> List[str]:
        """
        Compresse plusieurs fichiers.

        Args:
            filepaths: Liste des chemins de fichiers
            output_dir: Dossier de sortie (None = écrase les fichiers sources)

        Returns:
            Liste des chemins des fichiers compressés
        """
        compressed_files = []

        for filepath in filepaths:
            if output_dir:
                filename = Path(filepath).name
                output_path = str(Path(output_dir) / filename)
            else:
                output_path = None

            compressed_path = self.compress_file(filepath, output_path)
            compressed_files.append(compressed_path)

        return compressed_files

    def _save_optimized_png(self, img: np.ndarray, output_path: str):
        """
        Sauvegarde un PNG avec compression optimale.

        Args:
            img: Image à sauvegarder
            output_path: Chemin de sortie
        """
        # PNG compression level: 0-9 (9 = maximum)
        cv2.imwrite(output_path, img, [cv2.IMWRITE_PNG_COMPRESSION, 9])

    def _compress_to_target(self, img: np.ndarray, output_path: str, original_size: int) -> str:
        """
        Compresse une image jusqu'à atteindre la taille cible.

        Args:
            img: Image source
            output_path: Chemin de sortie
            original_size: Taille originale en bytes

        Returns:
            Chemin du fichier compressé
        """
        # Stratégie 1: Compression PNG maximale
        self._save_optimized_png(img, output_path)
        current_size = Path(output_path).stat().st_size

        if current_size <= self.max_size_bytes:
            return output_path

        print(f"  PNG compression not enough, trying quality reduction...")

        # Stratégie 2: Convertir en JPEG temporairement pour analyse
        # Puis reconvertir en PNG avec qualité réduite
        quality = 95

        while quality >= 50 and current_size > self.max_size_bytes:
            # Sauvegarder en JPEG avec qualité réduite
            temp_jpg = output_path.replace('.png', '_temp.jpg')
            cv2.imwrite(temp_jpg, img, [cv2.IMWRITE_JPEG_QUALITY, quality])

            # Recharger et sauvegarder en PNG
            temp_img = cv2.imread(temp_jpg)
            self._save_optimized_png(temp_img, output_path)

            current_size = Path(output_path).stat().st_size

            # Supprimer le fichier temporaire
            Path(temp_jpg).unlink(missing_ok=True)

            if current_size > self.max_size_bytes:
                quality -= 5

            print(f"  Quality {quality}: {current_size / 1024:.1f} KB")

        if current_size > self.max_size_bytes:
            print(f"  Warning: Could not compress below {self.max_size_mb} MB")
            print(f"  Consider reducing scan resolution or increasing max size")

        return output_path

    def optimize_directory(self, directory: str) -> dict:
        """
        Optimise tous les PNG dans un dossier.

        Args:
            directory: Chemin du dossier

        Returns:
            Dictionnaire avec les statistiques
        """
        dir_path = Path(directory)

        if not dir_path.exists():
            print(f"Error: Directory '{directory}' does not exist")
            return {}

        # Trouver tous les PNG
        png_files = list(dir_path.glob("*.png"))

        if not png_files:
            print(f"No PNG files found in '{directory}'")
            return {}

        print(f"Found {len(png_files)} PNG files\n")

        total_original = 0
        total_compressed = 0

        for i, png_file in enumerate(png_files, 1):
            print(f"[{i}/{len(png_files)}] {png_file.name}")

            original_size = png_file.stat().st_size
            total_original += original_size

            self.compress_file(str(png_file))

            compressed_size = png_file.stat().st_size
            total_compressed += compressed_size

            print()

        # Statistiques
        total_reduction = (1 - total_compressed / total_original) * 100 if total_original > 0 else 0

        stats = {
            'files': len(png_files),
            'original_size_mb': total_original / (1024 * 1024),
            'compressed_size_mb': total_compressed / (1024 * 1024),
            'reduction_percent': total_reduction
        }

        print("=== Compression Summary ===")
        print(f"Files processed: {stats['files']}")
        print(f"Original size: {stats['original_size_mb']:.2f} MB")
        print(f"Compressed size: {stats['compressed_size_mb']:.2f} MB")
        print(f"Space saved: {total_reduction:.1f}%")

        return stats


def main():
    """Fonction de test du module de compression."""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python compressor.py <file_or_directory> [max_size_mb]")
        return

    path = sys.argv[1]
    max_size_mb = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0

    compressor = ImageCompressor(max_size_mb=max_size_mb)

    # Vérifier si c'est un fichier ou un dossier
    path_obj = Path(path)

    if path_obj.is_file():
        # Compresser un fichier
        print(f"Compressing file: {path}")
        compressor.compress_file(path)

    elif path_obj.is_dir():
        # Optimiser un dossier
        print(f"Optimizing directory: {path}")
        compressor.optimize_directory(path)

    else:
        print(f"Error: '{path}' is not a valid file or directory")


if __name__ == "__main__":
    main()
