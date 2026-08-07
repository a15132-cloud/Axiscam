"""Endpoints REST que consume el frontend de chat (Capa 1)."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile

from axiscam_orchestrator.agent.orchestrator import AxiscamAgent
from axiscam_orchestrator.agent.state import EstadoInvalidoError, Job
from axiscam_orchestrator.api.schemas import GateRequest, JobDetalle, JobResumen, MensajeRequest
from axiscam_orchestrator.api.store import JobNoEncontradoError, JobStore

logger = logging.getLogger(__name__)
router = APIRouter()


def get_store(request: Request) -> JobStore:
    return request.app.state.store


def get_agent(request: Request) -> AxiscamAgent:
    return request.app.state.agent


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post("/jobs", response_model=JobDetalle)
async def crear_job(
    file: UploadFile = File(...),
    instrucciones: str = Form(""),
    store: JobStore = Depends(get_store),
    agent: AxiscamAgent = Depends(get_agent),
):
    """Sube un plano y dispara la Capa 3 (vision). Devuelve la pieza extraida
    para que el frontend muestre la tarjeta de confirmacion (gate 1)."""
    contenido = await file.read()
    media_type = file.content_type or "application/octet-stream"

    job = Job()
    try:
        await agent.iniciar_job_con_plano(job, contenido, media_type, instrucciones)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Error extrayendo plano")
        raise HTTPException(status_code=502, detail=f"Error extrayendo el plano: {exc}") from exc

    await store.guardar(job)
    return JobDetalle.desde_job(job)


@router.get("/jobs", response_model=list[JobResumen])
async def listar_jobs(store: JobStore = Depends(get_store)):
    jobs = await store.listar()
    return [
        JobResumen(id=j.id, estado=j.estado, pieza=j.pieza_extraida.pieza if j.pieza_extraida else None)
        for j in jobs
    ]


@router.get("/jobs/{job_id}", response_model=JobDetalle)
async def obtener_job(job_id: str, store: JobStore = Depends(get_store)):
    try:
        job = await store.obtener(job_id)
    except JobNoEncontradoError:
        raise HTTPException(status_code=404, detail="Job no encontrado")
    return JobDetalle.desde_job(job)


async def _guardar_y_responder(job: Job, store: JobStore) -> JobDetalle:
    await store.guardar(job)
    return JobDetalle.desde_job(job)


def _mensaje_para_continuar(aprobado: bool, comentario: str | None, que_corregir: str) -> str | None:
    """Arma la instruccion que se le pasa al agente al reanudar el loop tras un gate.

    En una aprobacion, el comentario (si existe) son instrucciones adicionales. En un
    rechazo, el agente necesita que se lo digamos explicitamente -- si solo le pasamos
    el comentario crudo (o nada), no tiene forma de saber que el resultado anterior fue
    rechazado y podria simplemente repetirlo.
    """
    if aprobado:
        return comentario
    motivo = f"Motivo: {comentario}" if comentario else "El usuario no dio un motivo especifico."
    return f"El usuario RECHAZO el resultado anterior. {motivo} {que_corregir}"


@router.post("/jobs/{job_id}/gate1", response_model=JobDetalle)
async def confirmar_plano(
    job_id: str,
    body: GateRequest,
    store: JobStore = Depends(get_store),
    agent: AxiscamAgent = Depends(get_agent),
):
    """Gate 1: el usuario confirma (o corrige/rechaza) los datos extraidos del plano."""
    job = await _obtener_o_404(job_id, store)
    try:
        job.confirmar_plano(body.aprobado, body.comentario)
    except EstadoInvalidoError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    if body.aprobado:
        # El comentario al aprobar (si lo hay) se pasa como instruccion adicional,
        # ej. "usa un chaflan de 45 grados en todas las aristas exteriores".
        job = await agent.continuar(job, mensaje_usuario=body.comentario)

    return await _guardar_y_responder(job, store)


@router.post("/jobs/{job_id}/gate2", response_model=JobDetalle)
async def confirmar_modelo(
    job_id: str,
    body: GateRequest,
    store: JobStore = Depends(get_store),
    agent: AxiscamAgent = Depends(get_agent),
):
    """Gate 2: el usuario aprueba (o rechaza) el modelo 3D antes de pasar a Mastercam."""
    job = await _obtener_o_404(job_id, store)
    try:
        job.confirmar_modelo(body.aprobado, body.comentario)
    except EstadoInvalidoError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    # Tanto si aprueba como si rechaza, el estado queda en MODELANDO_SOLIDWORKS
    # (ver Job.confirmar_modelo), asi que en ambos casos se puede seguir el loop.
    mensaje = _mensaje_para_continuar(
        body.aprobado, body.comentario, "Corrige el modelo 3D y vuelve a exportarlo a STEP."
    )
    job = await agent.continuar(job, mensaje_usuario=mensaje)

    return await _guardar_y_responder(job, store)


@router.post("/jobs/{job_id}/gate3", response_model=JobDetalle)
async def confirmar_gcode(
    job_id: str,
    body: GateRequest,
    store: JobStore = Depends(get_store),
    agent: AxiscamAgent = Depends(get_agent),
):
    """Gate 3: el usuario aprueba la simulacion de maquinado. Solo con esto el
    agente tiene permitido exportar el codigo G final -- ver state.py."""
    job = await _obtener_o_404(job_id, store)
    try:
        job.confirmar_gcode(body.aprobado, body.comentario)
    except EstadoInvalidoError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    # Con o sin aprobacion el estado queda en GENERANDO_MAQUINADO_MASTERCAM (ver
    # Job.confirmar_gcode): en un rechazo se le pide ajustar trayectorias/simular
    # de nuevo; en una aprobacion, el comentario tipicamente indica el
    # postprocesador/maquina destino, ej. "usa haas_st20_torno".
    mensaje = _mensaje_para_continuar(
        body.aprobado, body.comentario, "Ajusta la(s) trayectoria(s) y vuelve a simular el maquinado."
    )
    job = await agent.continuar(job, mensaje_usuario=mensaje)

    return await _guardar_y_responder(job, store)


@router.post("/jobs/{job_id}/mensaje", response_model=JobDetalle)
async def enviar_mensaje(
    job_id: str,
    body: MensajeRequest,
    store: JobStore = Depends(get_store),
    agent: AxiscamAgent = Depends(get_agent),
):
    """Mensaje de chat libre del usuario mientras el agente esta trabajando
    (correcciones, instrucciones adicionales) entre gates."""
    job = await _obtener_o_404(job_id, store)
    try:
        job = await agent.continuar(job, mensaje_usuario=body.mensaje)
    except EstadoInvalidoError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return await _guardar_y_responder(job, store)


async def _obtener_o_404(job_id: str, store: JobStore) -> Job:
    try:
        return await store.obtener(job_id)
    except JobNoEncontradoError:
        raise HTTPException(status_code=404, detail="Job no encontrado")
