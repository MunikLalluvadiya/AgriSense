import os
import sys
from pathlib import Path

# Extend package search path to include inner bitnbuild package
PROJECT_DIR = Path(__file__).resolve().parent.parent / 'AgriSense-main' / 'bitnbuild'
INNER_BITNBUILD = PROJECT_DIR / 'bitnbuild'

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

if INNER_BITNBUILD.exists() and str(INNER_BITNBUILD) not in __path__:
    __path__.append(str(INNER_BITNBUILD))
