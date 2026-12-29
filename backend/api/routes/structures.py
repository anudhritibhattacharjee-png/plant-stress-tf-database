"""Compatibility exports for the structures router."""

from importlib import import_module

_implementation = import_module("backend.app.routers.structures")
__all__ = [name for name in vars(_implementation) if not name.startswith("_")]
globals().update({name: getattr(_implementation, name) for name in __all__})
