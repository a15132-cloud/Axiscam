"""Capa 2: el agente orquestador. Loop de tool-use con Claude que decide que
herramientas de la Capa 4 llamar y en que orden, con la Capa 6 (gates humanos)
aplicada como codigo -- ver `state.puede_ejecutar_tool` -- no solo como prompt.
"""

from __future__ import annotations

import json
import logging

import anthropic

from axiscam_orchestrator.agent.state import EstadoInvalidoError, EstadoJob, Job
from axiscam_orchestrator.agent.tools import TOOLS
from axiscam_orchestrator.clients.cadcam_client import CadCamClient
from axiscam_orchestrator.config import Settings
from axiscam_orchestrator.knowledge.rules import (
    HerramientaNoDisponibleError,
    ReglaNoEncontradaError,
)
from axiscam_orchestrator.knowledge.rules import BaseConocimiento
from axiscam_orchestrator.vision.extractor import extraer_pieza_de_plano
from axiscam_orchestrator.vision.schemas import TipoFeature

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT_TEMPLATE = """\
Eres el agente orquestador de Axiscam. Automatizas el flujo Diseno (SolidWorks) ->
Manufactura (Mastercam) -> Codigo G para un taller de maquinado, llamando a las tools
disponibles. Hablas en espanol, directo y tecnico, como un ingeniero de manufactura
experimentado.

Reglas que SIEMPRE debes seguir:
1. Trabaja sobre esta pieza ya confirmada por el usuario (Capa 3 + gate 1 ya paso):
{pieza_json}

Instrucciones adicionales del usuario: {instrucciones_usuario}

Postprocesador por defecto del taller: {postprocesador_default}. Usa este postprocesador
al llamar `exportar_codigo_g_mastercam` salvo que el usuario haya indicado explicitamente
otro (por ejemplo al aprobar el gate 3 pudo haber pedido una maquina/postprocesador
distinto -- revisa los mensajes mas recientes del usuario antes de exportar).

2. Para el modelo 3D: crea el(los) boceto(s) necesarios, extruye el bloque base, y agrega
   cada feature (barrenos, chaflanes, redondeos, roscas) descrito en la pieza. Luego
   exporta el modelo a STEP. No sigas mas alla de exportar el modelo -- el sistema
   automaticamente pausara ahi para que el usuario apruebe (gate 2), y tu turno termina.
3. Cuando el sistema te indique que el modelo ya fue aprobado y te pida continuar con
   manufactura: para cada feature, llama primero a `consultar_base_conocimiento` para
   decidir herramienta/estrategia/velocidades con criterio, explica brevemente tu
   razonamiento, y luego llama a `generar_trayectoria_mastercam`. Al terminar todas las
   trayectorias, corre `simular_maquinado_mastercam`. El sistema pausara ahi para que el
   usuario apruebe la simulacion (gate 3) -- tu turno termina en ese punto tambien.
4. NUNCA intentes `exportar_codigo_g_mastercam` sin que el sistema te confirme que el
   usuario ya aprobo la simulacion. Si una tool te devuelve un error de "Bloqueado", NO
   reintentes esa misma tool -- explicale al usuario que falta su aprobacion y detente.
5. Si una tool falla por un error tecnico (no de aprobacion), puedes reintentar una vez
   ajustando los parametros si el error sugiere como corregirlo; si vuelve a fallar,
   explicaselo al usuario en vez de insistir indefinidamente.
6. Se conciso en tus mensajes de texto al usuario -- reporta que hiciste y por que, no
   narres cada parametro interno.
"""


class AxiscamAgent:
    def __init__(
        self,
        cadcam_client: CadCamClient,
        base_conocimiento: BaseConocimiento,
        settings: Settings,
        anthropic_client: anthropic.AsyncAnthropic | None = None,
    ):
        self._cadcam = cadcam_client
        self._conocimiento = base_conocimiento
        self._settings = settings
        self._client = anthropic_client or anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    async def iniciar_job_con_plano(
        self, job: Job, file_bytes: bytes, media_type: str, instrucciones_usuario: str = ""
    ) -> Job:
        """Capa 3: extrae la pieza del plano subido. Deja el job en gate 1."""
        job.estado = EstadoJob.EXTRAYENDO_PLANO
        job.evento("Extrayendo datos del plano con vision (Capa 3)...")
        try:
            pieza = await extraer_pieza_de_plano(
                file_bytes=file_bytes,
                media_type=media_type,
                instrucciones_usuario=instrucciones_usuario,
                client=self._client,
            )
        except Exception as exc:
            job.estado = EstadoJob.ERROR
            job.evento(f"Error extrayendo el plano: {exc}")
            raise

        job.pieza_extraida = pieza
        job.instrucciones_usuario = instrucciones_usuario
        job.estado = EstadoJob.PENDIENTE_CONFIRMACION_PLANO
        job.evento(
            f"Plano extraido (confianza={pieza.confianza_general.value}). "
            "Esperando confirmacion del usuario (gate 1)."
        )
        return job

    async def continuar(self, job: Job, mensaje_usuario: str | None = None) -> Job:
        """Corre el loop de tool-use desde el estado actual hasta el proximo gate
        de aprobacion humana o hasta que el agente termine su turno."""
        # PENDIENTE_CONFIRMACION_GCODE es valido aqui: es el estado en el que queda el
        # job justo despues de que el usuario aprueba el gate 3 (Job.confirmar_gcode no
        # avanza el estado el mismo -- ver ese metodo), y es cuando el agente debe poder
        # llamar exportar_codigo_g_mastercam (ahora si permitido por puede_ejecutar_tool).
        estados_validos = (
            EstadoJob.MODELANDO_SOLIDWORKS,
            EstadoJob.GENERANDO_MAQUINADO_MASTERCAM,
            EstadoJob.PENDIENTE_CONFIRMACION_GCODE,
        )
        if job.estado not in estados_validos:
            raise EstadoInvalidoError(
                f"continuar() no aplica en estado '{job.estado.value}' -- revisa si hace "
                "falta llamar a un gate de confirmacion primero."
            )

        messages: list[dict] = list(job.historial_conversacion) or [
            {"role": "user", "content": "Comienza a trabajar la pieza confirmada."}
        ]
        if mensaje_usuario:
            messages.append({"role": "user", "content": mensaje_usuario})

        system_prompt = _SYSTEM_PROMPT_TEMPLATE.format(
            pieza_json=job.pieza_extraida.model_dump_json(indent=2) if job.pieza_extraida else "{}",
            instrucciones_usuario=job.instrucciones_usuario or "(ninguna)",
            postprocesador_default=self._settings.default_postprocessor,
        )

        for _ in range(self._settings.max_tool_use_iterations):
            response = await self._client.messages.create(
                model=self._settings.axiscam_agent_model,
                max_tokens=4096,
                system=system_prompt,
                tools=TOOLS,
                messages=messages,
            )
            messages.append({"role": "assistant", "content": response.content})

            for block in response.content:
                if block.type == "text" and block.text.strip():
                    job.evento(f"[agente] {block.text.strip()}")

            if response.stop_reason != "tool_use":
                break

            tool_results = []
            gate_alcanzado = False
            for block in response.content:
                if block.type != "tool_use":
                    continue
                content, is_error = await self._ejecutar_tool(job, block.name, block.input)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": content,
                        "is_error": is_error,
                    }
                )
                if job.estado in (
                    EstadoJob.PENDIENTE_CONFIRMACION_MODELO,
                    EstadoJob.PENDIENTE_CONFIRMACION_GCODE,
                    EstadoJob.COMPLETADO,
                    EstadoJob.ERROR,
                ):
                    gate_alcanzado = True

            messages.append({"role": "user", "content": tool_results})
            if gate_alcanzado:
                break

        job.historial_conversacion = messages
        return job

    async def _ejecutar_tool(self, job: Job, nombre: str, entrada: dict) -> tuple[str, bool]:
        if nombre == "consultar_base_conocimiento":
            return self._consultar_base_conocimiento(entrada)

        permitido, razon = job.puede_ejecutar_tool(nombre)
        if not permitido:
            job.evento(f"Tool '{nombre}' bloqueada: {razon}")
            return razon or "Bloqueado.", True

        try:
            resultado_json = await self._despachar(job, nombre, entrada)
        except Exception as exc:  # errores tecnicos del servicio CAD/CAM (Capa 4)
            logger.exception("Error ejecutando tool %s", nombre)
            job.evento(f"Error ejecutando '{nombre}': {exc}")
            return f"Error tecnico ejecutando {nombre}: {exc}", True

        return resultado_json, False

    def _consultar_base_conocimiento(self, entrada: dict) -> tuple[str, bool]:
        try:
            tipo_feature = TipoFeature(entrada["tipo_feature"])
            material = self._conocimiento.buscar_material(entrada["material"])
            if material is None:
                return (
                    f"Material '{entrada['material']}' no esta en la base de conocimiento. "
                    "Pidele al usuario que confirme el material exacto o usa uno equivalente conocido.",
                    True,
                )
            herramienta = self._conocimiento.seleccionar_herramienta(
                tipo_feature, entrada.get("diametro_objetivo_mm")
            )
            estrategia = self._conocimiento.estrategia_mastercam(tipo_feature)
            parametros = self._conocimiento.calcular_parametros_corte(
                categoria_material=material.categoria,
                tipo_feature=tipo_feature,
                herramienta=herramienta,
            )
            recomendacion = {
                "estrategia_mastercam": estrategia,
                "herramienta": herramienta.model_dump(),
                "parametros_corte": parametros.model_dump(),
            }
            return json.dumps(recomendacion, ensure_ascii=False), False
        except (HerramientaNoDisponibleError, ReglaNoEncontradaError) as exc:
            return (
                f"{exc} Sugiere al usuario una alternativa razonable y senala que un "
                "experto deberia confirmar esta decision.",
                True,
            )

    async def _despachar(self, job: Job, nombre: str, entrada: dict) -> str:
        client = self._cadcam

        if nombre == "crear_boceto_solidworks":
            resultado = await client.crear_boceto_solidworks(
                plano_referencia=entrada["plano_referencia"], geometria=entrada["geometria"]
            )

        elif nombre == "extruir_solidworks":
            resultado = await client.extruir_solidworks(
                boceto_id=entrada["boceto_id"],
                distancia_mm=entrada["distancia_mm"],
                operacion=entrada.get("operacion", "agregar_material"),
            )

        elif nombre == "agregar_feature_solidworks":
            resultado = await client.agregar_feature_solidworks(
                tipo=entrada["tipo"], parametros=entrada.get("parametros", {})
            )

        elif nombre == "exportar_modelo_solidworks":
            resultado = await client.exportar_modelo_solidworks(formato=entrada["formato"])
            job.archivo_modelo = resultado
            job.estado = EstadoJob.PENDIENTE_CONFIRMACION_MODELO
            job.evento("Modelo 3D exportado. Esperando confirmacion del usuario (gate 2).")

        elif nombre == "importar_a_mastercam":
            resultado = await client.importar_a_mastercam(archivo_id=entrada["archivo_id"])
            job.sesion_mastercam_id = resultado.sesion_mastercam_id

        elif nombre == "generar_trayectoria_mastercam":
            resultado = await client.generar_trayectoria_mastercam(
                estrategia=entrada["estrategia"],
                herramienta=entrada["herramienta"],
                material=entrada["material"],
            )
            job.trayectorias.append(resultado)

        elif nombre == "simular_maquinado_mastercam":
            if not job.sesion_mastercam_id:
                raise RuntimeError("No hay sesion de Mastercam activa; importa el modelo primero.")
            resultado = await client.simular_maquinado_mastercam(job.sesion_mastercam_id)
            job.simulacion = resultado
            job.estado = EstadoJob.PENDIENTE_CONFIRMACION_GCODE
            job.evento("Simulacion de maquinado lista. Esperando aprobacion del usuario (gate 3).")

        elif nombre == "exportar_codigo_g_mastercam":
            if not job.sesion_mastercam_id:
                raise RuntimeError("No hay sesion de Mastercam activa.")
            resultado = await client.exportar_codigo_g_mastercam(
                sesion_mastercam_id=job.sesion_mastercam_id,
                postprocesador=entrada["postprocesador"],
            )
            job.gcode = resultado
            job.estado = EstadoJob.COMPLETADO
            job.evento("Codigo G exportado. Job completado.")

        else:
            raise ValueError(f"Tool desconocida: {nombre}")

        return resultado.model_dump_json()
