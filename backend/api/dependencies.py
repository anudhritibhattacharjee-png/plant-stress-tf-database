"""Backward-compatible API dependency exports."""

from typing import Generator, Tuple

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from backend.app.routers.dependencies import get_db, get_pagination

__all__ = [
    "Depends",
    "Generator",
    "Query",
    "Session",
    "Tuple",
    "get_db",
    "get_pagination",
]
