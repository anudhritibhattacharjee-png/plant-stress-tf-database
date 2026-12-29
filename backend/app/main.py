"""
PhytoStress TF Atlas - Main FastAPI Application
==============================================
Exposes validated transcription factors, plant species, stress conditions,
target genes, pathways, research papers, FASTA protein sequences, AlphaFold 3D
models, and STRING/FunCoup PPI networks.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from backend.app.auth import HMACAuthMiddleware
from backend.app.config import Settings, settings
from backend.app.nonce_store import create_nonce_store
from backend.app.rate_limit import RateLimitMiddleware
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

def create_app(app_settings: Settings = settings) -> FastAPI:
    application = FastAPI(
        title="PhytoStress TF Atlas API",
        description=(
            "Production-grade RESTful API serving curated plant stress transcription factor "
            "dossiers, physical FASTA sequences, AlphaFold 3D coordinates, and PPI networks."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        debug=app_settings.DEBUG,
    )
    application.add_middleware(
        RateLimitMiddleware,
        api_prefix=app_settings.API_V1_PREFIX,
        api_limit=app_settings.RATE_LIMIT_REQUESTS,
        health_limit=app_settings.HEALTH_RATE_LIMIT_REQUESTS,
        window_seconds=app_settings.RATE_LIMIT_WINDOW_SECONDS,
        trusted_proxy_networks=app_settings.trusted_proxy_networks,
    )
    application.add_middleware(
        HMACAuthMiddleware,
        settings=app_settings,
        nonce_store=create_nonce_store(app_settings.HMAC_NONCE_STORE_URL),
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.allowed_cors_origins,
        allow_credentials=False,
        allow_methods=["GET"],
        allow_headers=["Accept", "Content-Type"],
    )

    @application.get("/", include_in_schema=False)
    def root():
        return RedirectResponse(url="/docs")

    api_prefix = app_settings.API_V1_PREFIX
    application.include_router(health_router, prefix=api_prefix)
    application.include_router(tf_router, prefix=api_prefix)
    application.include_router(plants_router, prefix=api_prefix)
    application.include_router(families_router, prefix=api_prefix)
    application.include_router(stress_router, prefix=api_prefix)
    application.include_router(papers_router, prefix=api_prefix)
    application.include_router(pathways_router, prefix=api_prefix)
    application.include_router(targets_router, prefix=api_prefix)
    application.include_router(sequences_router, prefix=api_prefix)
    application.include_router(structures_router, prefix=api_prefix)
    application.include_router(interactions_router, prefix=api_prefix)
    application.include_router(search_router, prefix=api_prefix)
    return application


app = create_app()

__all__ = ["app", "create_app"]
