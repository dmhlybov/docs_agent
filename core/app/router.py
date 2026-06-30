from modules.router import router


def setup_router(app):
    app.include_router(router)
    return app
