from contextlib import asynccontextmanager
from fastapi import FastAPI
from api.infra.web.routes.router import router
from api.infra.container.container import container


@asynccontextmanager
async def lifespan(app: FastAPI):
    container.wire(
        modules=[
            "api.infra.web.routes.router",
        ]
    )

    # Conecta ao banco de dados
    db_connection = container.database_connection()
    await db_connection.connect()

    # Inicializa OCR
    ocr_service = container.ocr_service()
    await ocr_service.initialize()

    # Inicializa LLM
    llm_service = container.llm_service()
    await llm_service.initialize()

    yield

    try:
        await db_connection.disconnect()
    except Exception:
        pass
    finally:
        container.unwire()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Talent Acquisition AI",
        description="API para aquisição de talentos com IA",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.include_router(router)

    return app


app = create_app()
