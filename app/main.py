from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db import close_mongo_connection, connect_to_mongo
from app.routers import artworks, commissions
from app.services.artwork_service import ensure_seed_data


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Connects storage, seeds fake catalog if needed, then cleans up on shutdown."""
    await connect_to_mongo()
    await ensure_seed_data()
    yield
    await close_mongo_connection()


def create_app() -> FastAPI:
    """Builds the FastAPI application with CORS and artwork routes."""
    settings = get_settings()
    application = FastAPI(
        title="Brho's store API",
        description="Backend for the cute art gallery — fake seed data until real uploads.",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(artworks.router)
    application.include_router(commissions.router)

    @application.get("/health")
    async def health() -> dict[str, str]:
        """Simple liveness check for local and hosted deploys."""
        mode = "memory" if settings.use_memory else "mongo"
        return {"status": "ok", "storage": mode}

    return application


app = create_app()
