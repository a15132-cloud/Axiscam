"""Cliente de la Capa 4 (cadcam-service). Dos implementaciones detras de un mismo Protocol:

- `HttpCadCamClient`: llama al servicio .NET real via REST (produccion, sobre el
  servidor Windows con SolidWorks/Mastercam -- ver docs/WINDOWS_SETUP.md).
- `SimulationCadCamClient`: implementacion in-process que genera resultados
  sinteticos pero con la misma forma, para poder correr y probar todo el stack
  (agente + frontend) sin Windows/licencias. Es la contraparte Python de
  `Axiscam.CadCamService.Simulation` en el servicio .NET.

`get_cadcam_client()` elige cual usar segun `Settings.cadcam_mode` /
`Settings.cadcam_service_url`, para que el resto del orquestador nunca sepa
(ni le importe) cual esta corriendo.
"""

from __future__ import annotations

import logging
import uuid
from typing import Protocol

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from axiscam_orchestrator.clients.models import (
    BocetoResult,
    ExportarModeloResult,
    ExtruirResult,
    FeatureResult,
    GCodeResult,
    ImportarMastercamResult,
    SimulacionResult,
    TrayectoriaResult,
)
from axiscam_orchestrator.config import Settings

logger = logging.getLogger(__name__)


class CadCamClient(Protocol):
    async def crear_boceto_solidworks(self, plano_referencia: str, geometria: list[dict]) -> BocetoResult: ...

    async def extruir_solidworks(
        self, boceto_id: str, distancia_mm: float, operacion: str
    ) -> ExtruirResult: ...

    async def agregar_feature_solidworks(self, tipo: str, parametros: dict) -> FeatureResult: ...

    async def exportar_modelo_solidworks(self, formato: str) -> ExportarModeloResult: ...

    async def importar_a_mastercam(self, archivo_id: str) -> ImportarMastercamResult: ...

    async def generar_trayectoria_mastercam(
        self, estrategia: str, herramienta: str, material: str
    ) -> TrayectoriaResult: ...

    async def simular_maquinado_mastercam(self, sesion_mastercam_id: str) -> SimulacionResult: ...

    async def exportar_codigo_g_mastercam(
        self, sesion_mastercam_id: str, postprocesador: str
    ) -> GCodeResult: ...


def _retrying():
    """Backoff exponencial ante fallos transitorios del servicio (Capa 2, manejo de errores)."""
    return retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(httpx.TransportError),
    )


class HttpCadCamClient:
    """Habla con el servicio .NET real (Capa 4) desplegado en el servidor Windows."""

    def __init__(self, base_url: str, timeout_s: float = 60.0):
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout_s)

    async def aclose(self) -> None:
        await self._client.aclose()

    @_retrying()
    async def _post(self, path: str, payload: dict) -> dict:
        response = await self._client.post(path, json=payload)
        response.raise_for_status()
        return response.json()

    async def crear_boceto_solidworks(self, plano_referencia: str, geometria: list[dict]) -> BocetoResult:
        data = await self._post(
            "/solidworks/sketches", {"planoReferencia": plano_referencia, "geometria": geometria}
        )
        return BocetoResult.model_validate(data)

    async def extruir_solidworks(
        self, boceto_id: str, distancia_mm: float, operacion: str
    ) -> ExtruirResult:
        data = await self._post(
            "/solidworks/features/extrude",
            {"bocetoId": boceto_id, "distanciaMm": distancia_mm, "operacion": operacion},
        )
        return ExtruirResult.model_validate(data)

    async def agregar_feature_solidworks(self, tipo: str, parametros: dict) -> FeatureResult:
        data = await self._post("/solidworks/features", {"tipo": tipo, "parametros": parametros})
        return FeatureResult.model_validate(data)

    async def exportar_modelo_solidworks(self, formato: str) -> ExportarModeloResult:
        data = await self._post("/solidworks/export", {"formato": formato})
        return ExportarModeloResult.model_validate(data)

    async def importar_a_mastercam(self, archivo_id: str) -> ImportarMastercamResult:
        data = await self._post("/mastercam/import", {"archivoId": archivo_id})
        return ImportarMastercamResult.model_validate(data)

    async def generar_trayectoria_mastercam(
        self, estrategia: str, herramienta: str, material: str
    ) -> TrayectoriaResult:
        data = await self._post(
            "/mastercam/toolpaths",
            {"estrategia": estrategia, "herramienta": herramienta, "material": material},
        )
        return TrayectoriaResult.model_validate(data)

    async def simular_maquinado_mastercam(self, sesion_mastercam_id: str) -> SimulacionResult:
        data = await self._post(
            "/mastercam/simulate", {"sesionMastercamId": sesion_mastercam_id}
        )
        return SimulacionResult.model_validate(data)

    async def exportar_codigo_g_mastercam(
        self, sesion_mastercam_id: str, postprocesador: str
    ) -> GCodeResult:
        data = await self._post(
            "/mastercam/post",
            {"sesionMastercamId": sesion_mastercam_id, "postprocesador": postprocesador},
        )
        return GCodeResult.model_validate(data)


class SimulationCadCamClient:
    """Genera resultados sinteticos realistas. No requiere Windows/SolidWorks/Mastercam.

    Permite probar el orquestador y el frontend de punta a punta. Espejo Python
    de `Axiscam.CadCamService.Simulation` (C#) -- mismo contrato, mismos numeros
    aproximados, para que una demo en este modo se sienta representativa de lo
    que hara el servicio real.
    """

    def __init__(self) -> None:
        self._bocetos: dict[str, list[dict]] = {}

    @staticmethod
    def _id(prefix: str) -> str:
        return f"{prefix}_{uuid.uuid4().hex[:10]}"

    async def crear_boceto_solidworks(self, plano_referencia: str, geometria: list[dict]) -> BocetoResult:
        boceto_id = self._id("sketch")
        self._bocetos[boceto_id] = geometria
        logger.info("[sim] boceto creado %s en plano %s (%d entidades)", boceto_id, plano_referencia, len(geometria))
        return BocetoResult(boceto_id=boceto_id, plano_referencia=plano_referencia, entidades=len(geometria))

    async def extruir_solidworks(
        self, boceto_id: str, distancia_mm: float, operacion: str = "agregar_material"
    ) -> ExtruirResult:
        feature_id = self._id("feat")
        logger.info("[sim] extrusion %s desde %s, %.2fmm, %s", feature_id, boceto_id, distancia_mm, operacion)
        return ExtruirResult(
            feature_id=feature_id, boceto_id=boceto_id, distancia_mm=distancia_mm, operacion=operacion
        )

    async def agregar_feature_solidworks(self, tipo: str, parametros: dict) -> FeatureResult:
        feature_id = self._id("feat")
        logger.info("[sim] feature %s tipo=%s params=%s", feature_id, tipo, parametros)
        return FeatureResult(feature_id=feature_id, tipo=tipo)

    async def exportar_modelo_solidworks(self, formato: str) -> ExportarModeloResult:
        archivo_id = self._id("model")
        logger.info("[sim] modelo exportado %s formato=%s", archivo_id, formato)
        return ExportarModeloResult(
            archivo_id=archivo_id,
            formato=formato,
            url_descarga=f"/simulacion/archivos/{archivo_id}.{formato.lower()}",
            url_preview_3d=f"/simulacion/preview/{archivo_id}",
        )

    async def importar_a_mastercam(self, archivo_id: str) -> ImportarMastercamResult:
        sesion_id = self._id("mc")
        logger.info("[sim] mastercam import sesion=%s archivo=%s", sesion_id, archivo_id)
        return ImportarMastercamResult(sesion_mastercam_id=sesion_id, archivo_id=archivo_id)

    async def generar_trayectoria_mastercam(
        self, estrategia: str, herramienta: str, material: str
    ) -> TrayectoriaResult:
        trayectoria_id = self._id("toolpath")
        logger.info(
            "[sim] trayectoria %s estrategia=%s herramienta=%s material=%s",
            trayectoria_id, estrategia, herramienta, material,
        )
        return TrayectoriaResult(
            trayectoria_id=trayectoria_id,
            estrategia=estrategia,
            herramienta_id=herramienta,
            tiempo_estimado_min=round(2.5 + hash(trayectoria_id) % 50 / 10, 1),
            advertencias=[],
        )

    async def simular_maquinado_mastercam(self, sesion_mastercam_id: str) -> SimulacionResult:
        simulacion_id = self._id("simul")
        logger.info("[sim] simulacion %s de sesion %s", simulacion_id, sesion_mastercam_id)
        return SimulacionResult(
            simulacion_id=simulacion_id,
            url_video_preview=f"/simulacion/video/{simulacion_id}.mp4",
            colisiones_detectadas=False,
            tiempo_ciclo_estimado_min=round(3.0 + hash(simulacion_id) % 80 / 10, 1),
            resumen="Simulacion sintetica (modo simulation): sin colisiones detectadas, "
            "recorridos de aproximacion y retraccion dentro de parametros normales.",
        )

    async def exportar_codigo_g_mastercam(
        self, sesion_mastercam_id: str, postprocesador: str
    ) -> GCodeResult:
        gcode_id = self._id("gcode")
        preview = (
            "%\n"
            "O0001 (AXISCAM - SIMULACION)\n"
            "(POSTPROCESADOR: {pp})\n"
            "G20 G17 G40 G49 G80 G90\n"
            "T1 M06\n"
            "G00 G90 X0. Y0.\n"
            "G43 H01 Z1.\n"
            "S8000 M03\n"
            "G01 Z-1. F20.\n"
            "... (gcode de ejemplo truncado, sesion={sesion}) ...\n"
            "M30\n"
            "%\n"
        ).format(pp=postprocesador, sesion=sesion_mastercam_id)
        logger.info("[sim] gcode %s postprocesador=%s", gcode_id, postprocesador)
        return GCodeResult(
            gcode_id=gcode_id,
            postprocesador=postprocesador,
            url_descarga=f"/simulacion/gcode/{gcode_id}.nc",
            numero_lineas=248,
            preview=preview,
        )


def get_cadcam_client(settings: Settings) -> CadCamClient:
    if settings.cadcam_mode == "solidworks_mastercam" and settings.cadcam_service_url:
        logger.info("Usando HttpCadCamClient -> %s", settings.cadcam_service_url)
        return HttpCadCamClient(settings.cadcam_service_url)
    logger.info("Usando SimulationCadCamClient (modo simulacion, sin SolidWorks/Mastercam reales)")
    return SimulationCadCamClient()
