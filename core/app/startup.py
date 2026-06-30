import logging
from core.app.logging import enable_asyncio_debug

log = logging.getLogger(__name__)


async def startup_event():
    await enable_asyncio_debug()


async def shutdown_event(): ...
