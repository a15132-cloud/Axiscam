"""Capa 3: extraccion de datos estructurados de un plano usando Claude (vision).

Usa tool-use forzado (tool_choice) para que la respuesta sea SIEMPRE el JSON
tipado de `PiezaExtraida`, nunca texto libre que haya que parsear con regex.
"""

from __future__ import annotations

import base64
import logging

import anthropic
from anthropic.types import ToolParam

from axiscam_orchestrator.config import get_settings
from axiscam_orchestrator.vision.schemas import PiezaExtraida

logger = logging.getLogger(__name__)

FORMATOS_SOPORTADOS_DIRECTAMENTE = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/webp",
}

FORMATOS_QUE_REQUIEREN_CONVERSION = {
    "image/vnd.dwg",
    "application/dxf",
    "image/vnd.dxf",
}

_TOOL_NAME = "reportar_pieza_extraida"

_SYSTEM_PROMPT = """\
Eres un ingeniero de manufactura experto en lectura de planos mecanicos (dibujo tecnico
industrial), con dominio de las normas ISO 1101 y ASME Y14.5 para tolerancias geometricas
(GD&T). Tu trabajo es leer un plano (imagen o PDF) y extraer TODA la informacion relevante
para poder fabricar la pieza: vistas, cotas, tolerancias, simbolos GD&T, material y notas
del cajetin (title block).

Reglas estrictas:
1. Reporta SOLO lo que esta explicitamente en el plano. No inventes ni asumas valores que
   no puedas leer con claridad.
2. Si una medida, tolerancia o el material no se pueden leer con certeza, repórtalos de
   todas formas con tu mejor lectura, pero marca su campo con confianza "baja" o "media" y
   agrega la ruta de ese campo a `campos_para_revisar`. Nunca omitas un campo porque tengas
   dudas — el humano decide si tu lectura es correcta, tu trabajo es señalar la duda.
3. Si el plano tiene multiples vistas (frontal, superior, lateral, isometrica, cortes),
   combina la informacion de todas para construir una sola lista de features coherente,
   sin duplicar el mismo barreno/chaflan visto desde dos vistas distintas.
4. Usa milimetros salvo que el cajetin indique explicitamente otra unidad (en cuyo caso
   conviertes a mm y lo indicas en notas_adicionales).
5. Llama a la herramienta `reportar_pieza_extraida` exactamente una vez con el resultado
   completo. No respondas con texto libre.
"""

_USER_INSTRUCTION = """\
Extrae la informacion completa de este plano para fabricarlo. Instrucciones adicionales
del usuario sobre la pieza (pueden estar vacias): {instrucciones_usuario}
"""


def _tool_schema() -> ToolParam:
    schema = PiezaExtraida.model_json_schema()
    schema.pop("title", None)
    return {
        "name": _TOOL_NAME,
        "description": "Reporta el resultado completo y estructurado de leer el plano.",
        "input_schema": schema,
    }


def _document_block(file_bytes: bytes, media_type: str) -> dict:
    if media_type not in FORMATOS_SOPORTADOS_DIRECTAMENTE:
        if media_type in FORMATOS_QUE_REQUIEREN_CONVERSION:
            raise ValueError(
                f"Formato '{media_type}' (DXF/DWG) todavia no se procesa directamente. "
                "Convierte el archivo a PDF o imagen (PNG/JPG) antes de subirlo. "
                "Soporte nativo de DXF/DWG esta en el roadmap de Fase 2."
            )
        raise ValueError(f"Formato de archivo no soportado: {media_type}")

    encoded = base64.standard_b64encode(file_bytes).decode("utf-8")
    block_type = "document" if media_type == "application/pdf" else "image"
    return {
        "type": block_type,
        "source": {
            "type": "base64",
            "media_type": media_type,
            "data": encoded,
        },
    }


class ExtraccionFallidaError(RuntimeError):
    """Claude no devolvio una llamada valida a la tool de reporte."""


async def extraer_pieza_de_plano(
    file_bytes: bytes,
    media_type: str,
    instrucciones_usuario: str = "",
    client: anthropic.AsyncAnthropic | None = None,
) -> PiezaExtraida:
    """Manda el plano a Claude y devuelve el JSON tipado de la pieza (Capa 3).

    El resultado de esta funcion SIEMPRE debe mostrarse al usuario para confirmacion
    antes de que el orquestador llame a cualquier tool de SolidWorks (Capa 6, gate 1).
    """
    settings = get_settings()
    owns_client = client is None
    client = client or anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    document = _document_block(file_bytes, media_type)
    tool = _tool_schema()

    try:
        response = await client.messages.create(
            model=settings.axiscam_vision_model,
            max_tokens=4096,
            system=_SYSTEM_PROMPT,
            tools=[tool],
            tool_choice={"type": "tool", "name": _TOOL_NAME},
            messages=[
                {
                    "role": "user",
                    "content": [
                        document,
                        {
                            "type": "text",
                            "text": _USER_INSTRUCTION.format(
                                instrucciones_usuario=instrucciones_usuario or "(ninguna)"
                            ),
                        },
                    ],
                }
            ],
        )
    finally:
        if owns_client:
            await client.close()

    for block in response.content:
        if block.type == "tool_use" and block.name == _TOOL_NAME:
            pieza = PiezaExtraida.model_validate(block.input)
            logger.info(
                "Pieza extraida: %s (confianza=%s, %d features, %d campos a revisar)",
                pieza.pieza,
                pieza.confianza_general,
                len(pieza.features),
                len(pieza.campos_para_revisar),
            )
            return pieza

    raise ExtraccionFallidaError(
        f"Claude no devolvio una tool_use de '{_TOOL_NAME}'. stop_reason={response.stop_reason}"
    )
