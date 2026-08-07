"""Modelos de resultado de las 8 tools de la Capa 4 (SolidWorks/Mastercam).

Estos son el contrato entre `orchestrator` (Python) y `cadcam-service` (.NET) --
tanto la implementacion HTTP real como la de simulacion devuelven estos mismos
tipos, para que el resto del sistema no le importe cual esta corriendo.
"""

from __future__ import annotations

from pydantic import BaseModel


class BocetoResult(BaseModel):
    boceto_id: str
    plano_referencia: str
    entidades: int


class ExtruirResult(BaseModel):
    feature_id: str
    boceto_id: str
    distancia_mm: float
    operacion: str


class FeatureResult(BaseModel):
    feature_id: str
    tipo: str


class ExportarModeloResult(BaseModel):
    archivo_id: str
    formato: str
    url_descarga: str
    url_preview_3d: str | None = None


class ImportarMastercamResult(BaseModel):
    sesion_mastercam_id: str
    archivo_id: str


class TrayectoriaResult(BaseModel):
    trayectoria_id: str
    estrategia: str
    herramienta_id: str
    tiempo_estimado_min: float
    advertencias: list[str] = []


class SimulacionResult(BaseModel):
    simulacion_id: str
    url_video_preview: str | None = None
    colisiones_detectadas: bool
    tiempo_ciclo_estimado_min: float
    resumen: str


class GCodeResult(BaseModel):
    gcode_id: str
    postprocesador: str
    url_descarga: str
    numero_lineas: int
    preview: str
