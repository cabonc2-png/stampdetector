"""
Module de découpe des timbres avec marges configurables.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Optional
from .detector import StampRegion


class StampCropper:
    """Classe pour découper les timbres détectés."""

    # Conversion mm vers inches
    MM_TO_INCHES = 1 / 25.4

    def __init__(self, margin_mm: float = 1.0):
        """
        Initialise le découpeur de timbres.

        Args:
            margin_mm: Marge autour de chaque timbre en millimètres
        """
        self.margin_mm = margin_mm

    def crop_stamps(self,
                   image: np.ndarray,
                   regions: List[StampRegion],
                   output_dir: str,
                   dpi: int = 300,
                   prefix: str = "stamp") -> List[str]:
        """
        Découpe tous les timbres détectés et les sauvegarde.

        Args:
            image: Image source (BGR)
            regions: Liste des régions de timbres
            output_dir: Dossier de sortie
            dpi: Résolution de l'image en DPI (pour calculer la marge)
            prefix: Préfixe des fichiers de sortie

        Returns:
            Liste des chemins des fichiers créés
        """
        if not regions:
            print("No stamps to crop")
            return []

        # Créer le dossier de sortie
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Calculer la marge en pixels
        margin_px = self._mm_to_pixels(self.margin_mm, dpi)

        print(f"Margin: {self.margin_mm}mm = {margin_px}px at {dpi} DPI")

        saved_files = []

        # Découper chaque timbre
        for i, region in enumerate(regions):
            # Ajouter la marge
            x1 = max(0, region.x - margin_px)
            y1 = max(0, region.y - margin_px)
            x2 = min(image.shape[1], region.x + region.width + margin_px)
            y2 = min(image.shape[0], region.y + region.height + margin_px)

            # Extraire la région
            stamp_img = image[y1:y2, x1:x2]

            # Générer le nom de fichier
            filename = f"{prefix}_{i+1:03d}.png"
            filepath = output_path / filename

            # Sauvegarder
            cv2.imwrite(str(filepath), stamp_img)

            print(f"Saved: {filepath} ({stamp_img.shape[1]}x{stamp_img.shape[0]}px)")

            saved_files.append(str(filepath))

        print(f"\nCropped {len(saved_files)} stamps to: {output_dir}")

        return saved_files

    def crop_single_stamp(self,
                         image: np.ndarray,
                         region: StampRegion,
                         dpi: int = 300) -> np.ndarray:
        """
        Découpe un seul timbre.

        Args:
            image: Image source (BGR)
            region: Région du timbre
            dpi: Résolution en DPI

        Returns:
            Image du timbre découpé
        """
        # Calculer la marge en pixels
        margin_px = self._mm_to_pixels(self.margin_mm, dpi)

        # Ajouter la marge
        x1 = max(0, region.x - margin_px)
        y1 = max(0, region.y - margin_px)
        x2 = min(image.shape[1], region.x + region.width + margin_px)
        y2 = min(image.shape[0], region.y + region.height + margin_px)

        # Extraire la région
        return image[y1:y2, x1:x2]

    def _mm_to_pixels(self, mm: float, dpi: int) -> int:
        """
        Convertit des millimètres en pixels selon les DPI.

        Args:
            mm: Valeur en millimètres
            dpi: Résolution en DPI

        Returns:
            Valeur en pixels
        """
        inches = mm * self.MM_TO_INCHES
        pixels = int(inches * dpi)
        return pixels

    def preview_crops(self,
                     image: np.ndarray,
                     regions: List[StampRegion],
                     dpi: int = 300):
        """
        Prévisualise les découpes sur l'image.

        Args:
            image: Image source
            regions: Régions à découper
            dpi: Résolution en DPI
        """
        preview = image.copy()
        margin_px = self._mm_to_pixels(self.margin_mm, dpi)

        for i, region in enumerate(regions):
            # Rectangle de la détection (vert)
            cv2.rectangle(preview,
                         (region.x, region.y),
                         (region.x + region.width, region.y + region.height),
                         (0, 255, 0), 2)

            # Rectangle avec marge (bleu)
            x1 = max(0, region.x - margin_px)
            y1 = max(0, region.y - margin_px)
            x2 = min(image.shape[1], region.x + region.width + margin_px)
            y2 = min(image.shape[0], region.y + region.height + margin_px)

            cv2.rectangle(preview,
                         (x1, y1),
                         (x2, y2),
                         (255, 0, 0), 2)

            # Numéro
            cv2.putText(preview,
                       f"#{i+1}",
                       (region.x, region.y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX,
                       0.7, (0, 255, 0), 2)

        # Afficher
        cv2.imshow("Crop Preview (Green=Detection, Blue=With Margin)", preview)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


def main():
    """Fonction de test du module de découpe."""
    import sys
    from .detector import StampDetector

    if len(sys.argv) < 2:
        print("Usage: python cropper.py <image_path> [output_dir] [dpi]")
        return

    image_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "output"
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 300

    # Charger l'image
    image = cv2.imread(image_path)

    if image is None:
        print(f"Error: Could not load image '{image_path}'")
        return

    print(f"Image loaded: {image.shape}")

    # Détecter les timbres
    detector = StampDetector()
    regions = detector.detect(image)

    if not regions:
        print("No stamps detected!")
        return

    # Découper
    cropper = StampCropper(margin_mm=1.0)

    # Prévisualiser
    print("\nShowing preview... Press any key to continue")
    cropper.preview_crops(image, regions, dpi)

    # Découper et sauvegarder
    saved_files = cropper.crop_stamps(image, regions, output_dir, dpi)

    print("\n=== Cropping Results ===")
    for filepath in saved_files:
        print(f"  {filepath}")


if __name__ == "__main__":
    main()
