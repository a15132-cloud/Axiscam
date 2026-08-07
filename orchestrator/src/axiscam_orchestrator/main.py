"""Punto de entrada de la app FastAPI del orquestador (Capa 2)."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

import anthropic
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from axiscam_orchestrator.agent.orchestrator import AxiscamAgent
from axiscam_orchestrator.api.routes import router
from axiscam_orchestrator.api.store import JobStore
from axiscam_orchestrator.clients.cadcam_client import get_cadcam_client
from axiscam_orchestrator.config import get_settings
from axiscam_orchestrator.knowledge.rules import BaseConocimiento


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logging.basicConfig(level=settings.axiscam_log_level)

    anthropic_client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
    cadcam_client = get_cadcam_client(settings)
    base_conocimiento = BaseConocimiento()

    app.state.store = JobStore()
    app.state.agent = AxiscamAgent(
        cadcam_client=cadcam_client,
        base_conocimiento=base_conocimiento,
        settings=settings,
        anthropic_client=anthropic_client,
    )
    logging.getLogger(__name__).info("Axiscam orchestrator listo. CADCAM_MODE=%s", settings.cadcam_mode)

    yield

    await anthropic_client.close()
    aclose = getattr(cadcam_client, "aclose", None)
    if aclose:
        await aclose()


def create_app() -> FastAPI:
    app = FastAPI(title="Axiscam Orchestrator", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Fase 1 / desarrollo. Restringir en produccion.
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()
