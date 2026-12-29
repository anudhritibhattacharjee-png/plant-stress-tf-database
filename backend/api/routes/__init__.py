"""Backward-compatible router exports."""

from backend.app.routers import (
    families_router,
    health_router,
    interactions_router,
    papers_router,
    pathways_router,
    plants_router,
    search_router,
    sequences_router,
    stress_router,
    structures_router,
    targets_router,
    tf_router,
)

__all__ = [
    "health_router",
    "tf_router",
    "plants_router",
    "families_router",
    "stress_router",
    "papers_router",
    "pathways_router",
    "targets_router",
    "sequences_router",
    "structures_router",
    "interactions_router",
    "search_router",
]
