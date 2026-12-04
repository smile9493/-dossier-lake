#!/usr/bin/env python3
"""Thin shim: canonical validator lives at repo root (server + skill share one copy)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from validate_dossier import *  # noqa: F401,F403

if __name__ == "__main__":
    from validate_dossier import main
    sys.exit(main())
