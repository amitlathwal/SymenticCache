from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.config import get_settings
from app.llm.registry import ProviderRegistry


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    registry = ProviderRegistry(get_settings())
    app.state.provider_registry = registry

    try:
        yield
    finally:
        registry.close()


# Application Factory: creates an independent FastAPI application.
def create_app() -> FastAPI:
    app = FastAPI(
        title="Knowledge Assistant",
        lifespan=lifespan,
    )

    app.include_router(router)

    return app


app = create_app()
