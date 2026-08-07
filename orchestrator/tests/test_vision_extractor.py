from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from axiscam_orchestrator.vision.extractor import (
    ExtraccionFallidaError,
    extraer_pieza_de_plano,
)
from axiscam_orchestrator.vision.schemas import NivelConfianza

PIEZA_VALIDA = {
    "pieza": "placa_soporte",
    "material": "Aluminio 6061",
    "dimensiones": {"largo_mm": 100, "ancho_mm": 50, "espesor_mm": 10},
    "features": [
        {
            "tipo": "barreno",
            "descripcion": "Barreno pasante",
            "parametros": {"diametro_mm": 8},
            "posicion": {"x_mm": 50, "y_mm": 25},
            "tolerancia_mm": 0.05,
            "confianza": "alta",
        }
    ],
    "acabado_superficial": None,
    "cantidad": 1,
    "cajetin": {"unidades": "mm"},
    "notas_adicionales": [],
    "confianza_general": "alta",
    "campos_para_revisar": [],
}


def _fake_client(tool_input: dict, stop_reason: str = "tool_use", tool_name: str = "reportar_pieza_extraida"):
    block = SimpleNamespace(type="tool_use", name=tool_name, input=tool_input)
    response = SimpleNamespace(content=[block], stop_reason=stop_reason)
    client = SimpleNamespace()
    client.messages = SimpleNamespace(create=AsyncMock(return_value=response))
    client.close = AsyncMock()
    return client


async def test_extrae_pieza_valida_desde_imagen():
    client = _fake_client(PIEZA_VALIDA)

    pieza = await extraer_pieza_de_plano(
        file_bytes=b"fake-png-bytes",
        media_type="image/png",
        instrucciones_usuario="hazla en aluminio",
        client=client,
    )

    assert pieza.pieza == "placa_soporte"
    assert pieza.material == "Aluminio 6061"
    assert pieza.dimensiones.largo_mm == 100
    assert len(pieza.features) == 1
    assert pieza.features[0].parametros["diametro_mm"] == 8
    assert pieza.confianza_general == NivelConfianza.ALTA
    client.messages.create.assert_awaited_once()
    _, kwargs = client.messages.create.call_args
    assert kwargs["tool_choice"] == {"type": "tool", "name": "reportar_pieza_extraida"}


async def test_marca_baja_confianza_para_revision_humana():
    pieza_dudosa = {**PIEZA_VALIDA, "confianza_general": "baja", "campos_para_revisar": ["material"]}
    client = _fake_client(pieza_dudosa)

    pieza = await extraer_pieza_de_plano(
        file_bytes=b"fake-pdf-bytes", media_type="application/pdf", client=client
    )

    assert pieza.requiere_revision_cuidadosa() is True
    assert "material" in pieza.campos_para_revisar


async def test_error_si_no_hay_tool_use():
    client = _fake_client(PIEZA_VALIDA, tool_name="otra_tool")

    with pytest.raises(ExtraccionFallidaError):
        await extraer_pieza_de_plano(
            file_bytes=b"fake-png-bytes", media_type="image/png", client=client
        )


async def test_rechaza_formato_dxf_sin_llamar_api():
    client = _fake_client(PIEZA_VALIDA)

    with pytest.raises(ValueError, match="DXF/DWG"):
        await extraer_pieza_de_plano(
            file_bytes=b"fake-dxf-bytes", media_type="application/dxf", client=client
        )

    client.messages.create.assert_not_awaited()
