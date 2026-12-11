"""Entry point Windows: python src/main.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from network_toolkit.app import main

if __name__ == "__main__":
    raise SystemExit(main())
