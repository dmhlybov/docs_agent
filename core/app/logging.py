import asyncio
import logging


# В формат добавили поле user
FMT = "%(asctime)s - %(filename)s:%(lineno)d - %(funcName)s - %(message)s"


_LOGGING_INITIALIZED = False


def setup_logging(app=None) -> logging.Logger:
    global _LOGGING_INITIALIZED
    if _LOGGING_INITIALIZED:
        return logging.getLogger()

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    sh = logging.StreamHandler()
    sh.setFormatter(logging.Formatter(FMT))
    root.addHandler(sh)

    _LOGGING_INITIALIZED = True
    return root


async def enable_asyncio_debug():
    loop = asyncio.get_running_loop()
    loop.set_debug(True)
    loop.slow_callback_duration = 0.05
    logging.getLogger("asyncio").setLevel(logging.WARNING)
