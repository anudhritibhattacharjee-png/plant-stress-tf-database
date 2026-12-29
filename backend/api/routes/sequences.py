"""Compatibility exports for the sequences router."""

from importlib import import_module

_implementation = import_module("backend.app.routers.sequences")
__all__ = [name for name in vars(_implementation) if not name.startswith("_")]
globals().update({name: getattr(_implementation, name) for name in __all__})
