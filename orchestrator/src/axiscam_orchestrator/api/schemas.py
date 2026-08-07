"""Modelos de request/response del API REST (Capa 1 <-> Capa 2)."""

from __future__ import annotations

from pydantic import BaseModel

from axiscam_orchestrator.agent.state import Aprobacion, EstadoJob
from axiscam_orchestrator.clients.models import ExportarModeloResult, GCodeResult, SimulacionResult
from axiscam_orchestrator.vision.schemas import PiezaExtraida


class GateRequest(BaseModel):
    aprobado: bool
    comentario: str | None = None


class MensajeRequest(BaseModel):
    mensaje: str


class JobResumen(BaseModel):
    id: str
    estado: EstadoJob
    pieza: str | None = None


class JobDetalle(BaseModel):
    id: str
    estado: EstadoJob
    pieza_extraida: PiezaExtraida | None
    archivo_modelo: ExportarModeloResult | None
    simulacion: SimulacionResult | None
    gcode: GCodeResult | None
    log_eventos: list[str]
    aprobacion_plano: Aprobacion | None
    aprobacion_modelo: Aprobacion | None
    aprobacion_gcode: Aprobacion | None

    @classmethod
    def desde_job(cls, job) -> "JobDetalle":
        return cls(
            id=job.id,
            estado=job.estado,
            pieza_extraida=job.pieza_extraida,
            archivo_modelo=job.archivo_modelo,
            simulacion=job.simulacion,
            gcode=job.gcode,
            log_eventos=job.log_eventos,
            aprobacion_plano=job.aprobacion_plano,
            aprobacion_modelo=job.aprobacion_modelo,
            aprobacion_gcode=job.aprobacion_gcode,
        )
