"""Capa 6: maquina de estados de un job, con los 3 gates de aprobacion humana
obligatorios como una salvaguarda a NIVEL DE CODIGO -- no solo de prompt.

El LLM puede "decidir" llamar cualquier tool en cualquier momento; este modulo
es lo que efectivamente bloquea la ejecucion de una tool si el gate que le
corresponde todavia no fue aprobado por un humano.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field

from axiscam_orchestrator.clients.models import (
    ExportarModeloResult,
    GCodeResult,
    SimulacionResult,
    TrayectoriaResult,
)
from axiscam_orchestrator.vision.schemas import PiezaExtraida


class EstadoJob(str, Enum):
    ESPERANDO_PLANO = "esperando_plano"
    EXTRAYENDO_PLANO = "extrayendo_plano"
    PENDIENTE_CONFIRMACION_PLANO = "pendiente_confirmacion_plano"  # gate 1
    MODELANDO_SOLIDWORKS = "modelando_solidworks"
    PENDIENTE_CONFIRMACION_MODELO = "pendiente_confirmacion_modelo"  # gate 2
    GENERANDO_MAQUINADO_MASTERCAM = "generando_maquinado_mastercam"
    PENDIENTE_CONFIRMACION_GCODE = "pendiente_confirmacion_gcode"  # gate 3
    COMPLETADO = "completado"
    ERROR = "error"


# Que tools de la Capa 4 pertenecen a cada tramo del flujo, y que estado minimo
# del job se requiere para poder ejecutarlas.
TOOLS_SOLIDWORKS = frozenset(
    {
        "crear_boceto_solidworks",
        "extruir_solidworks",
        "agregar_feature_solidworks",
        "exportar_modelo_solidworks",
    }
)
TOOLS_MASTERCAM_TRAYECTORIA = frozenset(
    {"importar_a_mastercam", "generar_trayectoria_mastercam", "simular_maquinado_mastercam"}
)
TOOLS_EXPORTAR_GCODE = frozenset({"exportar_codigo_g_mastercam"})

ESTADOS_QUE_PERMITEN_SOLIDWORKS = frozenset(
    {EstadoJob.MODELANDO_SOLIDWORKS}
)
ESTADOS_QUE_PERMITEN_MASTERCAM_TRAYECTORIA = frozenset(
    {EstadoJob.GENERANDO_MAQUINADO_MASTERCAM}
)
ESTADOS_QUE_PERMITEN_EXPORTAR_GCODE = frozenset(
    {EstadoJob.PENDIENTE_CONFIRMACION_GCODE}
)


class Aprobacion(BaseModel):
    aprobado: bool
    en: datetime
    comentario: str | None = None


class Job(BaseModel):
    id: str = Field(default_factory=lambda: f"job_{uuid.uuid4().hex[:12]}")
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    estado: EstadoJob = EstadoJob.ESPERANDO_PLANO

    instrucciones_usuario: str = ""
    pieza_extraida: PiezaExtraida | None = None

    archivo_modelo: ExportarModeloResult | None = None
    sesion_mastercam_id: str | None = None
    trayectorias: list[TrayectoriaResult] = Field(default_factory=list)
    simulacion: SimulacionResult | None = None
    gcode: GCodeResult | None = None

    aprobacion_plano: Aprobacion | None = None
    aprobacion_modelo: Aprobacion | None = None
    aprobacion_gcode: Aprobacion | None = None

    historial_conversacion: list[dict] = Field(default_factory=list)
    log_eventos: list[str] = Field(default_factory=list)

    def evento(self, mensaje: str) -> None:
        self.log_eventos.append(f"[{datetime.now(timezone.utc).isoformat()}] {mensaje}")

    # ---- Gate 1: confirmacion del plano extraido ----
    def confirmar_plano(self, aprobado: bool, comentario: str | None = None) -> None:
        if self.estado != EstadoJob.PENDIENTE_CONFIRMACION_PLANO:
            raise EstadoInvalidoError(
                f"No se puede confirmar el plano en estado '{self.estado.value}'"
            )
        self.aprobacion_plano = Aprobacion(
            aprobado=aprobado, en=datetime.now(timezone.utc), comentario=comentario
        )
        if aprobado:
            self.estado = EstadoJob.MODELANDO_SOLIDWORKS
            self.evento("Gate 1 aprobado: datos del plano confirmados por el usuario.")
        else:
            self.estado = EstadoJob.ESPERANDO_PLANO
            self.evento(f"Gate 1 rechazado: {comentario or 'sin comentario'}")

    # ---- Gate 2: confirmacion del modelo 3D ----
    def confirmar_modelo(self, aprobado: bool, comentario: str | None = None) -> None:
        if self.estado != EstadoJob.PENDIENTE_CONFIRMACION_MODELO:
            raise EstadoInvalidoError(
                f"No se puede confirmar el modelo en estado '{self.estado.value}'"
            )
        self.aprobacion_modelo = Aprobacion(
            aprobado=aprobado, en=datetime.now(timezone.utc), comentario=comentario
        )
        if aprobado:
            self.estado = EstadoJob.GENERANDO_MAQUINADO_MASTERCAM
            self.evento("Gate 2 aprobado: modelo 3D confirmado por el usuario.")
        else:
            self.estado = EstadoJob.MODELANDO_SOLIDWORKS
            self.evento(f"Gate 2 rechazado: {comentario or 'sin comentario'}")

    # ---- Gate 3: confirmacion antes de exportar G-code final ----
    def confirmar_gcode(self, aprobado: bool, comentario: str | None = None) -> None:
        if self.estado != EstadoJob.PENDIENTE_CONFIRMACION_GCODE:
            raise EstadoInvalidoError(
                f"No se puede confirmar el codigo G en estado '{self.estado.value}'"
            )
        self.aprobacion_gcode = Aprobacion(
            aprobado=aprobado, en=datetime.now(timezone.utc), comentario=comentario
        )
        if not aprobado:
            self.estado = EstadoJob.GENERANDO_MAQUINADO_MASTERCAM
            self.evento(f"Gate 3 rechazado: {comentario or 'sin comentario'}")
        else:
            self.evento("Gate 3 aprobado: usuario autorizo exportar codigo G final.")
            # El estado avanza a COMPLETADO solo despues de que el agente efectivamente
            # ejecute exportar_codigo_g_mastercam (ver orchestrator.py), no aqui.

    def puede_ejecutar_tool(self, nombre_tool: str) -> tuple[bool, str | None]:
        """Devuelve (permitido, razon_si_bloqueado). Es la salvaguarda dura de Capa 6."""
        if nombre_tool in TOOLS_SOLIDWORKS:
            if self.estado in ESTADOS_QUE_PERMITEN_SOLIDWORKS:
                return True, None
            return False, (
                "Bloqueado: falta que el usuario confirme los datos del plano (gate 1) "
                "antes de modelar en SolidWorks."
            )
        if nombre_tool in TOOLS_MASTERCAM_TRAYECTORIA:
            if self.estado in ESTADOS_QUE_PERMITEN_MASTERCAM_TRAYECTORIA:
                return True, None
            return False, (
                "Bloqueado: falta que el usuario confirme el modelo 3D (gate 2) "
                "antes de generar trayectorias en Mastercam."
            )
        if nombre_tool in TOOLS_EXPORTAR_GCODE:
            gate3_aprobado = bool(self.aprobacion_gcode and self.aprobacion_gcode.aprobado)
            if self.estado in ESTADOS_QUE_PERMITEN_EXPORTAR_GCODE and gate3_aprobado:
                return True, None
            return False, (
                "Bloqueado: falta que el usuario apruebe explicitamente la simulacion de "
                "maquinado (gate 3) antes de exportar el codigo G final. Esta pieza se "
                "fabricara en una maquina fisica -- nunca se salta esta aprobacion."
            )
        return False, f"Tool desconocida: {nombre_tool}"


class EstadoInvalidoError(RuntimeError):
    pass
