"""
Module de gestion du scanner et acquisition d'images.
Support WIA (Windows Image Acquisition) et TWAIN.
"""

import sys
from typing import List, Optional, Tuple
import numpy as np
from pathlib import Path

# Try to import Windows-specific libraries
try:
    import win32com.client
    WIA_AVAILABLE = True
except ImportError:
    WIA_AVAILABLE = False
    print("Warning: pywin32 not installed. WIA scanner support disabled.")

try:
    import twain
    TWAIN_AVAILABLE = True
except ImportError:
    TWAIN_AVAILABLE = False
    print("Warning: python-twain not installed. TWAIN scanner support disabled.")


class Scanner:
    """Classe pour gérer l'acquisition d'images depuis un scanner."""

    SUPPORTED_DPI = [150, 300, 600, 1200]

    def __init__(self):
        """Initialise le gestionnaire de scanner."""
        self.wia_device = None
        self.twain_source = None
        self.backend = None

    def list_scanners(self) -> List[str]:
        """
        Liste tous les scanners disponibles.

        Returns:
            Liste des noms de scanners disponibles
        """
        scanners = []

        # Try WIA first (Windows)
        if WIA_AVAILABLE and sys.platform == 'win32':
            try:
                device_manager = win32com.client.Dispatch("WIA.DeviceManager")
                for i in range(1, device_manager.DeviceInfos.Count + 1):
                    device_info = device_manager.DeviceInfos.Item(i)
                    scanners.append(f"WIA: {device_info.Properties('Name').Value}")
            except Exception as e:
                print(f"Error listing WIA devices: {e}")

        # Try TWAIN
        if TWAIN_AVAILABLE:
            try:
                source_manager = twain.SourceManager(0)
                sources = source_manager.GetSourceList()
                for source in sources:
                    scanners.append(f"TWAIN: {source}")
            except Exception as e:
                print(f"Error listing TWAIN devices: {e}")

        if not scanners:
            print("No scanners found. Make sure:")
            print("  1. Scanner is connected and turned on")
            print("  2. Drivers are installed")
            print("  3. pywin32 or python-twain is installed")

        return scanners

    def select_scanner(self, index: int = 0) -> bool:
        """
        Sélectionne un scanner par son index.

        Args:
            index: Index du scanner dans la liste

        Returns:
            True si la sélection a réussi
        """
        scanners = self.list_scanners()

        if not scanners or index >= len(scanners):
            print(f"Invalid scanner index: {index}")
            return False

        scanner_name = scanners[index]

        # WIA device
        if scanner_name.startswith("WIA:"):
            if not WIA_AVAILABLE:
                print("WIA not available")
                return False
            try:
                device_manager = win32com.client.Dispatch("WIA.DeviceManager")
                self.wia_device = device_manager.DeviceInfos.Item(index + 1).Connect()
                self.backend = "WIA"
                print(f"Selected scanner: {scanner_name}")
                return True
            except Exception as e:
                print(f"Error selecting WIA device: {e}")
                return False

        # TWAIN device
        elif scanner_name.startswith("TWAIN:"):
            if not TWAIN_AVAILABLE:
                print("TWAIN not available")
                return False
            try:
                source_manager = twain.SourceManager(0)
                sources = source_manager.GetSourceList()
                twain_index = index - sum(1 for s in scanners[:index] if s.startswith("WIA:"))
                self.twain_source = source_manager.OpenSource(sources[twain_index])
                self.backend = "TWAIN"
                print(f"Selected scanner: {scanner_name}")
                return True
            except Exception as e:
                print(f"Error selecting TWAIN device: {e}")
                return False

        return False

    def scan(self, dpi: int = 300, output_path: Optional[str] = None) -> Optional[np.ndarray]:
        """
        Effectue un scan avec la résolution spécifiée.

        Args:
            dpi: Résolution en DPI (150, 300, 600, ou 1200)
            output_path: Chemin optionnel pour sauvegarder l'image

        Returns:
            Image scannée sous forme de tableau numpy (BGR) ou None en cas d'erreur
        """
        if dpi not in self.SUPPORTED_DPI:
            print(f"Unsupported DPI: {dpi}. Supported values: {self.SUPPORTED_DPI}")
            return None

        if self.backend == "WIA":
            return self._scan_wia(dpi, output_path)
        elif self.backend == "TWAIN":
            return self._scan_twain(dpi, output_path)
        else:
            print("No scanner selected. Call select_scanner() first.")
            return None

    def _scan_wia(self, dpi: int, output_path: Optional[str]) -> Optional[np.ndarray]:
        """Scan avec WIA."""
        if not self.wia_device:
            print("No WIA device selected")
            return None

        try:
            # Configure scan settings
            item = self.wia_device.Items(1)

            # Set DPI
            item.Properties("Horizontal Resolution").Value = dpi
            item.Properties("Vertical Resolution").Value = dpi

            # Set color mode (RGB)
            item.Properties("Current Intent").Value = 1  # Color

            print(f"Scanning at {dpi} DPI... Please wait.")

            # Perform scan
            image = item.Transfer()

            # Save to temporary file if needed
            if output_path:
                image.SaveFile(output_path)

                # Load with opencv
                import cv2
                img = cv2.imread(output_path)
                return img
            else:
                # Save to temp and load
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.bmp', delete=False) as tmp:
                    temp_path = tmp.name

                image.SaveFile(temp_path)

                import cv2
                img = cv2.imread(temp_path)

                # Clean up
                Path(temp_path).unlink(missing_ok=True)

                return img

        except Exception as e:
            print(f"Error during WIA scan: {e}")
            return None

    def _scan_twain(self, dpi: int, output_path: Optional[str]) -> Optional[np.ndarray]:
        """Scan avec TWAIN."""
        if not self.twain_source:
            print("No TWAIN source selected")
            return None

        try:
            # Configure TWAIN settings
            self.twain_source.SetCapability(
                twain.ICAP_XRESOLUTION,
                twain.TWTY_FIX32,
                float(dpi)
            )
            self.twain_source.SetCapability(
                twain.ICAP_YRESOLUTION,
                twain.TWTY_FIX32,
                float(dpi)
            )

            print(f"Scanning at {dpi} DPI... Please wait.")

            # Perform scan
            self.twain_source.RequestAcquire(0, 0)

            # Get image
            (handle, count) = self.twain_source.XferImageNatively()

            if handle:
                # Convert to numpy array
                import cv2
                from PIL import Image
                import io

                # Save to temp file
                if output_path:
                    twain.DIBToBMFile(handle, output_path)
                    img = cv2.imread(output_path)
                else:
                    import tempfile
                    with tempfile.NamedTemporaryFile(suffix='.bmp', delete=False) as tmp:
                        temp_path = tmp.name

                    twain.DIBToBMFile(handle, temp_path)
                    img = cv2.imread(temp_path)
                    Path(temp_path).unlink(missing_ok=True)

                return img

        except Exception as e:
            print(f"Error during TWAIN scan: {e}")
            return None

    def close(self):
        """Ferme la connexion au scanner."""
        if self.twain_source:
            try:
                self.twain_source.destroy()
            except:
                pass

        self.wia_device = None
        self.twain_source = None
        self.backend = None


def main():
    """Fonction de test du module scanner."""
    scanner = Scanner()

    print("=== Available Scanners ===")
    scanners = scanner.list_scanners()

    if not scanners:
        print("No scanners found!")
        return

    for i, name in enumerate(scanners):
        print(f"{i}: {name}")

    # Select first scanner
    if scanner.select_scanner(0):
        # Test scan at 300 DPI
        img = scanner.scan(dpi=300, output_path="test_scan.png")

        if img is not None:
            print(f"Scan successful! Image shape: {img.shape}")
        else:
            print("Scan failed!")

    scanner.close()


if __name__ == "__main__":
    main()
