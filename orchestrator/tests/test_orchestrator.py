from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from axiscam_orchestrator.agent.orchestrator import AxiscamAgent
from axiscam_orchestrator.agent.state import EstadoJob, Job
from axiscam_orchestrator.clients.cadcam_client import SimulationCadCamClient
from axiscam_orchestrator.config import Settings
from axiscam_orchestrator.knowledge.rules import BaseConocimiento
from axiscam_orchestrator.vision.schemas import Dimensiones, PiezaExtraida


def _pieza() -> PiezaExtraida:
    return PiezaExtraida(
        pieza="placa_soporte",
        material="Aluminio 6061",
        dimensiones=Dimensiones(largo_mm=100, ancho_mm=50, espesor_mm=10),
    )


def _job_en_modelando() -> Job:
    job = Job(pieza_extraida=_pieza())
    job.confirmar_plano  # noqa: B018 (solo referencia para dejar claro el flujo esperado)
    job.estado = EstadoJob.PENDIENTE_CONFIRMACION_PLANO
    job.confirmar_plano(aprobado=True)
    assert job.estado == EstadoJob.MODELANDO_SOLIDWORKS
    return job


def _tool_block(tool_id: str, name: str, input_: dict):
    return SimpleNamespace(type="tool_use", id=tool_id, name=name, input=input_)


def _text_block(text: str):
    return SimpleNamespace(type="text", text=text)


def _response(content: list, stop_reason: str):
    return SimpleNamespace(content=content, stop_reason=stop_reason)


def _agent_con_respuestas(respuestas: list) -> AxiscamAgent:
    fake_anthropic = SimpleNamespace()
    fake_anthropic.messages = SimpleNamespace(create=AsyncMock(side_effect=respuestas))
    settings = Settings(anthropic_api_key="test-key")
    return AxiscamAgent(
        cadcam_client=SimulationCadCamClient(),
        base_conocimiento=BaseConocimiento(),
        settings=settings,
        anthropic_client=fake_anthropic,
    )


# ---- Gates a nivel de estado (Capa 6 como codigo, no solo prompt) ----


def test_gate1_bloquea_tools_de_solidworks_antes_de_confirmar():
    job = Job(pieza_extraida=_pieza())
    job.estado = EstadoJob.PENDIENTE_CONFIRMACION_PLANO
    permitido, razon = job.puede_ejecutar_tool("crear_boceto_solidworks")
    assert permitido is False
    assert "gate 1" in razon.lower() or "confirme" in razon.lower()


def test_gate2_bloquea_mastercam_antes_de_confirmar_modelo():
    job = _job_en_modelando()
    permitido, _ = job.puede_ejecutar_tool("importar_a_mastercam")
    assert permitido is False


def test_gate3_bloquea_exportar_gcode_sin_aprobacion_explicita():
    job = _job_en_modelando()
    job.estado = EstadoJob.PENDIENTE_CONFIRMACION_GCODE  # simulacion ya corrida
    # Aun sin aprobacion_gcode set, la tool debe seguir bloqueada.
    permitido, razon = job.puede_ejecutar_tool("exportar_codigo_g_mastercam")
    assert permitido is False
    assert "gate 3" in razon.lower() or "aprueb" in razon.lower()

    job.confirmar_gcode(aprobado=True)
    permitido, _ = job.puede_ejecutar_tool("exportar_codigo_g_mastercam")
    assert permitido is True


def test_confirmar_plano_rechazo_regresa_a_esperando_plano():
    job = Job(pieza_extraida=_pieza())
    job.estado = EstadoJob.PENDIENTE_CONFIRMACION_PLANO
    job.confirmar_plano(aprobado=False, comentario="el material esta mal leido")
    assert job.estado == EstadoJob.ESPERANDO_PLANO
    assert job.aprobacion_plano.aprobado is False


# ---- Loop del agente hasta el proximo gate ----


async def test_loop_se_detiene_en_gate2_tras_exportar_modelo():
    job = _job_en_modelando()

    respuestas = [
        _response(
            [_tool_block("t1", "crear_boceto_solidworks", {"plano_referencia": "XY", "geometria": []})],
            "tool_use",
        ),
        _response(
            [_tool_block("t2", "extruir_solidworks", {"boceto_id": "sketch_x", "distancia_mm": 10})],
            "tool_use",
        ),
        _response(
            [_tool_block("t3", "exportar_modelo_solidworks", {"formato": "STEP"})],
            "tool_use",
        ),
    ]
    agent = _agent_con_respuestas(respuestas)

    job = await agent.continuar(job)

    assert job.estado == EstadoJob.PENDIENTE_CONFIRMACION_MODELO
    assert job.archivo_modelo is not None
    assert job.archivo_modelo.formato == "STEP"


async def test_agente_no_ejecuta_exportar_gcode_sin_aprobacion_aunque_lo_pida():
    job = _job_en_modelando()
    job.estado = EstadoJob.GENERANDO_MAQUINADO_MASTERCAM  # gate 2 ya aprobado
    # OJO: gate 3 (aprobacion_gcode) NUNCA se aprobo.

    respuestas = [
        _response(
            [_tool_block("t1", "exportar_codigo_g_mastercam", {"postprocesador": "haas_vf2_mill"})],
            "tool_use",
        ),
        _response([_text_block("Entendido, no puedo exportar sin tu aprobacion.")], "end_turn"),
    ]
    agent = _agent_con_respuestas(respuestas)

    job = await agent.continuar(job)

    assert job.gcode is None
    assert job.estado != EstadoJob.COMPLETADO


async def test_flujo_real_gate3_aprobado_permite_exportar_gcode():
    """Regresion: confirmar_gcode(True) deja el job en PENDIENTE_CONFIRMACION_GCODE
    (no avanza el estado el mismo -- ver Job.confirmar_gcode), asi que continuar()
    debe aceptar ese estado como punto de partida valido, igual que lo hace la ruta
    real POST /jobs/{id}/gate3 (api/routes.py)."""
    job = _job_en_modelando()
    job.estado = EstadoJob.PENDIENTE_CONFIRMACION_GCODE
    job.sesion_mastercam_id = "mc_demo"
    job.simulacion = None  # no relevante para este test

    job.confirmar_gcode(aprobado=True)
    assert job.estado == EstadoJob.PENDIENTE_CONFIRMACION_GCODE  # no cambia aqui

    respuestas = [
        _response(
            [_tool_block("t1", "exportar_codigo_g_mastercam", {"postprocesador": "haas_vf2_mill"})],
            "tool_use",
        ),
    ]
    agent = _agent_con_respuestas(respuestas)

    job = await agent.continuar(job)

    assert job.estado == EstadoJob.COMPLETADO
    assert job.gcode is not None


async def test_consultar_base_conocimiento_da_recomendacion_usable():
    job = _job_en_modelando()
    job.estado = EstadoJob.GENERANDO_MAQUINADO_MASTERCAM

    respuestas = [
        _response(
            [
                _tool_block(
                    "t1",
                    "consultar_base_conocimiento",
                    {"tipo_feature": "barreno", "material": "Aluminio 6061", "diametro_objetivo_mm": 8},
                )
            ],
            "tool_use",
        ),
        _response([_text_block("Listo, usare una broca de carburo de 8mm.")], "end_turn"),
    ]
    agent = _agent_con_respuestas(respuestas)

    job = await agent.continuar(job)

    # No debe haber quedado bloqueada ni haber marcado error de estado del job
    assert job.estado == EstadoJob.GENERANDO_MAQUINADO_MASTERCAM
