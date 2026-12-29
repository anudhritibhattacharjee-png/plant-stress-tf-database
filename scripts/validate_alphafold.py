"""Backward-compatible wrapper for the reorganized script."""

import os
import sys
from importlib import import_module
from runpy import run_module

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

if __name__ == "__main__":
    run_module("scripts.validators.validate_alphafold", run_name="__main__")
else:
    _implementation = import_module("scripts.validators.validate_alphafold")
    __all__ = [name for name in vars(_implementation) if not name.startswith("_")]
    globals().update({name: getattr(_implementation, name) for name in __all__})
