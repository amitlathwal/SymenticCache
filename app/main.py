from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.config import get_settings
from app.llm.errors import ProviderError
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

    # Exception translation: converts provider failures into safe HTTP responses.
    # Exception translation: converts provider errors into HTTP responses.
    @app.exception_handler(ProviderError)
    async def provider_error_handler(
        _request: Request,
        exc: ProviderError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "type": type(exc).__name__,
                    "message": exc.message,
                }
            },
        )

    return app


app = create_app()
