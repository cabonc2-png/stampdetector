#!/usr/bin/env python3
"""
StampDetector-NG - Application principale
Scanner, détecter, découper et compresser automatiquement des timbres-poste.
"""

import sys
import argparse
import cv2
from pathlib import Path

from src import Scanner, StampDetector, StampCropper, ImageCompressor
from src.utils import (
    print_banner, select_from_list, confirm,
    ensure_directory, get_timestamp, validate_dpi,
    print_progress
)


def interactive_mode():
    """Mode interactif guidé."""
    print_banner("StampDetector-NG - Mode Interactif")

    # Initialiser les composants
    scanner = Scanner()
    detector = StampDetector()
    cropper = StampCropper(margin_mm=1.0)
    compressor = ImageCompressor(max_size_mb=10.0)

    # Étape 1: Choix de la source
    print("ÉTAPE 1: Source de l'image")
    print("  1. Scanner une nouvelle image")
    print("  2. Utiliser une image existante")

    source_choice = input("\nVotre choix (1 ou 2): ").strip()

    image = None
    dpi = 300

    if source_choice == "1":
        # Scanner
        print("\n--- Sélection du scanner ---")
        scanners = scanner.list_scanners()

        if not scanners:
            print("Aucun scanner trouvé!")
            print("Passez au mode fichier avec l'option 2.")
            return

        scanner_index = select_from_list(scanners, "Sélectionnez un scanner")

        if scanner_index is None:
            return

        if not scanner.select_scanner(scanner_index):
            print("Erreur lors de la sélection du scanner")
            return

        # Choix de la résolution
        print("\n--- Résolution de scan ---")
        print("  0. 150 DPI - Prévisualisation rapide")
        print("  1. 300 DPI - Usage standard (recommandé)")
        print("  2. 600 DPI - Haute qualité")
        print("  3. 1200 DPI - Très haute qualité")

        dpi_choice = input("\nVotre choix (0-3): ").strip()
        dpi_values = [150, 300, 600, 1200]
        dpi = dpi_values[int(dpi_choice)] if dpi_choice.isdigit() and 0 <= int(dpi_choice) <= 3 else 300

        print(f"\nRésolution sélectionnée: {dpi} DPI")

        # Scanner l'image
        print("\n--- Scan en cours ---")
        output_dir = ensure_directory("scans")
        scan_filename = f"scan_{get_timestamp()}.png"
        scan_path = output_dir / scan_filename

        image = scanner.scan(dpi=dpi, output_path=str(scan_path))

        if image is None:
            print("Erreur lors du scan")
            return

        print(f"✓ Image scannée: {scan_path}")

    elif source_choice == "2":
        # Fichier existant
        filepath = input("\nChemin de l'image: ").strip()

        image = cv2.imread(filepath)

        if image is None:
            print(f"Erreur: Impossible de charger '{filepath}'")
            return

        # Demander les DPI de l'image
        dpi_input = input("DPI de l'image (défaut: 300): ").strip()
        dpi = int(dpi_input) if dpi_input.isdigit() else 300

        print(f"✓ Image chargée: {filepath}")

    else:
        print("Choix invalide")
        return

    print(f"   Dimensions: {image.shape[1]}x{image.shape[0]} pixels")

    # Étape 2: Détection
    print("\n" + "="*50)
    print("ÉTAPE 2: Détection des timbres")
    print("="*50)

    regions = detector.detect(image, debug=False)

    if not regions:
        print("✗ Aucun timbre détecté!")
        print("\nSuggestions:")
        print("  - Augmentez la résolution de scan")
        print("  - Vérifiez l'éclairage et le contraste")
        print("  - Assurez-vous que les timbres sont bien visibles")
        return

    print(f"✓ {len(regions)} timbre(s) détecté(s)")

    for i, region in enumerate(regions):
        print(f"   #{i+1}: {region.width}x{region.height}px (confiance: {region.confidence:.2f})")

    # Prévisualisation
    if confirm("\nVoulez-vous prévisualiser les détections?", default=False):
        cropper.preview_crops(image, regions, dpi)

    # Étape 3: Découpe
    print("\n" + "="*50)
    print("ÉTAPE 3: Découpe des timbres")
    print("="*50)

    margin_input = input("Marge autour de chaque timbre en mm (défaut: 1.0): ").strip()
    margin_mm = float(margin_input) if margin_input else 1.0

    cropper.margin_mm = margin_mm

    output_dir = ensure_directory("output")
    prefix = input("Préfixe des fichiers (défaut: stamp): ").strip() or "stamp"

    print(f"\n--- Découpe en cours ---")
    saved_files = cropper.crop_stamps(image, regions, str(output_dir), dpi, prefix)

    if not saved_files:
        print("Erreur lors de la découpe")
        return

    print(f"✓ {len(saved_files)} fichier(s) créé(s)")

    # Étape 4: Compression
    print("\n" + "="*50)
    print("ÉTAPE 4: Compression des images")
    print("="*50)

    if confirm("\nVoulez-vous compresser les images?", default=True):
        max_size_input = input("Taille maximale par fichier en Mo (défaut: 10): ").strip()
        max_size_mb = float(max_size_input) if max_size_input else 10.0

        compressor.max_size_mb = max_size_mb
        compressor.max_size_bytes = int(max_size_mb * 1024 * 1024)

        print("\n--- Compression en cours ---")

        for i, filepath in enumerate(saved_files):
            print(f"\n[{i+1}/{len(saved_files)}] {Path(filepath).name}")
            compressor.compress_file(filepath)

        print("\n✓ Compression terminée")

    # Résumé final
    print("\n" + "="*50)
    print("RÉSUMÉ")
    print("="*50)
    print(f"Timbres détectés: {len(regions)}")
    print(f"Fichiers créés: {len(saved_files)}")
    print(f"Dossier de sortie: {output_dir}")
    print("\n✓ Traitement terminé avec succès!")

    # Nettoyer
    scanner.close()


def command_line_mode(args):
    """Mode ligne de commande."""
    # Scanner une image
    if args.scan:
        scanner = Scanner()
        scanners = scanner.list_scanners()

        if not scanners:
            print("No scanners found!")
            return

        print("Available scanners:")
        for i, name in enumerate(scanners):
            print(f"  {i}: {name}")

        scanner_index = args.scanner_index if args.scanner_index is not None else 0

        if not scanner.select_scanner(scanner_index):
            print("Failed to select scanner")
            return

        print(f"\nScanning at {args.dpi} DPI...")

        output_path = args.output if args.output else f"scan_{get_timestamp()}.png"
        ensure_directory(Path(output_path).parent)

        image = scanner.scan(dpi=args.dpi, output_path=output_path)

        if image is None:
            print("Scan failed")
            return

        print(f"Scan saved to: {output_path}")
        scanner.close()

    # Traiter une image existante
    elif args.input:
        image = cv2.imread(args.input)

        if image is None:
            print(f"Error: Could not load '{args.input}'")
            return

        print(f"Image loaded: {image.shape[1]}x{image.shape[0]}px")

        # Détecter
        detector = StampDetector()
        regions = detector.detect(image, debug=args.debug)

        if not regions:
            print("No stamps detected!")
            return

        print(f"Detected {len(regions)} stamps")

        # Découper
        output_dir = args.output if args.output else "output"
        cropper = StampCropper(margin_mm=args.margin)

        saved_files = cropper.crop_stamps(image, regions, output_dir, args.dpi, args.prefix)

        # Compresser
        if args.compress:
            compressor = ImageCompressor(max_size_mb=args.max_size)
            compressor.compress_files(saved_files)

        print(f"\n✓ Done! Files saved to: {output_dir}")


def main():
    """Point d'entrée principal."""
    parser = argparse.ArgumentParser(
        description="StampDetector-NG - Scanner, détecter et découper des timbres automatiquement",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    # Mode scan
    parser.add_argument('--scan', action='store_true',
                       help='Scanner une nouvelle image')
    parser.add_argument('--scanner-index', type=int, default=None,
                       help='Index du scanner à utiliser (défaut: 0)')

    # Mode fichier
    parser.add_argument('--input', '-i', type=str,
                       help='Chemin de l\'image à traiter')

    # Paramètres communs
    parser.add_argument('--dpi', type=int, default=300,
                       choices=[150, 300, 600, 1200],
                       help='Résolution en DPI (défaut: 300)')
    parser.add_argument('--output', '-o', type=str,
                       help='Dossier ou fichier de sortie')
    parser.add_argument('--margin', type=float, default=1.0,
                       help='Marge autour de chaque timbre en mm (défaut: 1.0)')
    parser.add_argument('--prefix', type=str, default='stamp',
                       help='Préfixe des fichiers de sortie (défaut: stamp)')

    # Compression
    parser.add_argument('--compress', '-c', action='store_true',
                       help='Compresser les images après découpe')
    parser.add_argument('--max-size', type=float, default=10.0,
                       help='Taille maximale en Mo (défaut: 10)')

    # Debug
    parser.add_argument('--debug', action='store_true',
                       help='Afficher les images intermédiaires')

    args = parser.parse_args()

    # Si aucun argument, mode interactif
    if not args.scan and not args.input:
        try:
            interactive_mode()
        except KeyboardInterrupt:
            print("\n\nInterrompu par l'utilisateur")
            sys.exit(0)
    else:
        command_line_mode(args)


if __name__ == "__main__":
    main()
