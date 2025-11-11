"""
StampDetector-NG
Application pour scanner, détecter, découper et compresser des timbres-poste.
"""

__version__ = "1.0.0"
__author__ = "StampDetector-NG Team"

from .scanner import Scanner
from .detector import StampDetector
from .cropper import StampCropper
from .compressor import ImageCompressor

__all__ = ['Scanner', 'StampDetector', 'StampCropper', 'ImageCompressor']
