from backend.app.routers.health import router as health_router
from backend.app.routers.transcription_factors import router as tf_router
from backend.app.routers.plants import router as plants_router
from backend.app.routers.families import router as families_router
from backend.app.routers.stress_conditions import router as stress_router
from backend.app.routers.papers import router as papers_router
from backend.app.routers.pathways import router as pathways_router
from backend.app.routers.targets import router as targets_router
from backend.app.routers.sequences import router as sequences_router
from backend.app.routers.structures import router as structures_router
from backend.app.routers.interactions import router as interactions_router
from backend.app.routers.search import router as search_router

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
