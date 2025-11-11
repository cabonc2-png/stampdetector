"""
Module de détection automatique des timbres sur une image.
Utilise OpenCV pour détecter les contours rectangulaires.
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class StampRegion:
    """Représente une région contenant un timbre."""
    x: int
    y: int
    width: int
    height: int
    confidence: float = 1.0

    @property
    def area(self) -> int:
        """Retourne l'aire de la région."""
        return self.width * self.height

    @property
    def bbox(self) -> Tuple[int, int, int, int]:
        """Retourne la bounding box (x, y, w, h)."""
        return (self.x, self.y, self.width, self.height)

    @property
    def corners(self) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        """Retourne les coins (top-left, bottom-right)."""
        return ((self.x, self.y), (self.x + self.width, self.y + self.height))


class StampDetector:
    """Classe pour détecter automatiquement les timbres sur une image."""

    def __init__(self,
                 min_stamp_area: int = 5000,
                 max_stamp_area: Optional[int] = None,
                 min_aspect_ratio: float = 0.5,
                 max_aspect_ratio: float = 2.0):
        """
        Initialise le détecteur de timbres.

        Args:
            min_stamp_area: Aire minimale d'un timbre en pixels²
            max_stamp_area: Aire maximale d'un timbre en pixels² (None = pas de limite)
            min_aspect_ratio: Ratio largeur/hauteur minimum
            max_aspect_ratio: Ratio largeur/hauteur maximum
        """
        self.min_stamp_area = min_stamp_area
        self.max_stamp_area = max_stamp_area
        self.min_aspect_ratio = min_aspect_ratio
        self.max_aspect_ratio = max_aspect_ratio

    def detect(self, image: np.ndarray, debug: bool = False) -> List[StampRegion]:
        """
        Détecte tous les timbres sur une image.

        Args:
            image: Image en BGR (numpy array)
            debug: Si True, affiche les images intermédiaires

        Returns:
            Liste des régions contenant des timbres
        """
        if image is None or image.size == 0:
            print("Error: Invalid image")
            return []

        # Convertir en niveaux de gris
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        if debug:
            cv2.imshow("1. Original Grayscale", gray)

        # Appliquer un flou pour réduire le bruit
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        if debug:
            cv2.imshow("2. Blurred", blurred)

        # Détection de contours avec Canny
        edges = cv2.Canny(blurred, 50, 150)

        if debug:
            cv2.imshow("3. Edges", edges)

        # Dilatation pour connecter les contours proches
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        dilated = cv2.dilate(edges, kernel, iterations=2)

        if debug:
            cv2.imshow("4. Dilated", dilated)

        # Trouver les contours
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        print(f"Found {len(contours)} contours")

        # Filtrer et extraire les régions de timbres
        stamp_regions = []

        for contour in contours:
            # Approximer le contour
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            # Obtenir la bounding box
            x, y, w, h = cv2.boundingRect(contour)

            # Calculer l'aire et le ratio
            area = w * h
            aspect_ratio = w / h if h > 0 else 0

            # Filtrer selon les critères
            if not self._is_valid_stamp(area, aspect_ratio):
                continue

            # Calculer un score de confiance basé sur la forme
            confidence = self._calculate_confidence(contour, approx)

            stamp_regions.append(StampRegion(x, y, w, h, confidence))

        # Trier par confiance décroissante
        stamp_regions.sort(key=lambda r: r.confidence, reverse=True)

        # Éliminer les régions qui se chevauchent (garder celle avec la meilleure confiance)
        stamp_regions = self._remove_overlaps(stamp_regions)

        print(f"Detected {len(stamp_regions)} stamps")

        # Afficher les résultats si debug
        if debug and stamp_regions:
            self._show_detections(image, stamp_regions)

        return stamp_regions

    def _is_valid_stamp(self, area: int, aspect_ratio: float) -> bool:
        """
        Vérifie si une région correspond aux critères d'un timbre.

        Args:
            area: Aire de la région
            aspect_ratio: Ratio largeur/hauteur

        Returns:
            True si valide
        """
        # Vérifier l'aire
        if area < self.min_stamp_area:
            return False

        if self.max_stamp_area and area > self.max_stamp_area:
            return False

        # Vérifier le ratio
        if aspect_ratio < self.min_aspect_ratio or aspect_ratio > self.max_aspect_ratio:
            return False

        return True

    def _calculate_confidence(self, contour: np.ndarray, approx: np.ndarray) -> float:
        """
        Calcule un score de confiance pour un contour.

        Args:
            contour: Contour original
            approx: Contour approximé

        Returns:
            Score de confiance entre 0 et 1
        """
        # Plus le contour est rectangulaire, plus le score est élevé
        # Un rectangle parfait a 4 coins

        num_corners = len(approx)

        if num_corners == 4:
            confidence = 1.0
        elif num_corners < 4:
            confidence = 0.5
        else:
            # Pénaliser les formes trop complexes
            confidence = max(0.3, 1.0 - (num_corners - 4) * 0.1)

        return confidence

    def _remove_overlaps(self, regions: List[StampRegion], iou_threshold: float = 0.3) -> List[StampRegion]:
        """
        Élimine les régions qui se chevauchent.

        Args:
            regions: Liste des régions
            iou_threshold: Seuil d'IoU pour considérer un chevauchement

        Returns:
            Liste filtrée sans chevauchements
        """
        if len(regions) <= 1:
            return regions

        filtered = []

        for i, region in enumerate(regions):
            is_overlapping = False

            for kept_region in filtered:
                iou = self._calculate_iou(region, kept_region)

                if iou > iou_threshold:
                    is_overlapping = True
                    break

            if not is_overlapping:
                filtered.append(region)

        return filtered

    def _calculate_iou(self, region1: StampRegion, region2: StampRegion) -> float:
        """
        Calcule l'IoU (Intersection over Union) entre deux régions.

        Args:
            region1: Première région
            region2: Deuxième région

        Returns:
            Score IoU entre 0 et 1
        """
        # Calculer l'intersection
        x1 = max(region1.x, region2.x)
        y1 = max(region1.y, region2.y)
        x2 = min(region1.x + region1.width, region2.x + region2.width)
        y2 = min(region1.y + region1.height, region2.y + region2.height)

        if x2 < x1 or y2 < y1:
            return 0.0

        intersection = (x2 - x1) * (y2 - y1)

        # Calculer l'union
        union = region1.area + region2.area - intersection

        if union == 0:
            return 0.0

        return intersection / union

    def _show_detections(self, image: np.ndarray, regions: List[StampRegion]):
        """
        Affiche les détections sur l'image.

        Args:
            image: Image originale
            regions: Liste des régions détectées
        """
        result = image.copy()

        for i, region in enumerate(regions):
            # Dessiner le rectangle
            cv2.rectangle(result,
                         (region.x, region.y),
                         (region.x + region.width, region.y + region.height),
                         (0, 255, 0), 3)

            # Ajouter le numéro
            cv2.putText(result,
                       f"#{i+1} ({region.confidence:.2f})",
                       (region.x, region.y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX,
                       0.7, (0, 255, 0), 2)

        cv2.imshow("5. Detected Stamps", result)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


def main():
    """Fonction de test du module de détection."""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python detector.py <image_path>")
        return

    image_path = sys.argv[1]

    # Charger l'image
    image = cv2.imread(image_path)

    if image is None:
        print(f"Error: Could not load image '{image_path}'")
        return

    print(f"Image loaded: {image.shape}")

    # Créer le détecteur
    detector = StampDetector(min_stamp_area=5000)

    # Détecter les timbres
    regions = detector.detect(image, debug=True)

    # Afficher les résultats
    print("\n=== Detection Results ===")
    for i, region in enumerate(regions):
        print(f"Stamp #{i+1}: {region.bbox} - Confidence: {region.confidence:.2f}")


if __name__ == "__main__":
    main()
