from fastapi import FastAPI
from core.app.middleware import setup_middleware
from core.app.logging import setup_logging
from core.app.router import setup_router
from core.app.startup import startup_event, shutdown_event


def create_app() -> FastAPI:
    setup_logging()

    app = FastAPI()

    setup_middleware(app)
    setup_router(app)

    async def _startup():
        await startup_event()

    async def _shutdown():
        await shutdown_event()

    app.on_event("startup")(_startup)
    app.on_event("shutdown")(_shutdown)

    return app
