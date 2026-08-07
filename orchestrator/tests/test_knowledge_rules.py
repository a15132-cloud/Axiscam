from __future__ import annotations

import pytest

from axiscam_orchestrator.knowledge.rules import (
    BaseConocimiento,
    HerramientaNoDisponibleError,
    ReglaNoEncontradaError,
)
from axiscam_orchestrator.vision.schemas import TipoFeature


@pytest.fixture(scope="module")
def base() -> BaseConocimiento:
    return BaseConocimiento()


def test_carga_materiales_herramientas_y_reglas(base: BaseConocimiento):
    assert len(base.materiales) > 0
    assert len(base.herramientas) > 0
    assert len(base.reglas_corte) > 0


def test_buscar_material_por_nombre_parcial(base: BaseConocimiento):
    material = base.buscar_material("aluminio 6061")
    assert material is not None
    assert material.categoria == "aluminio"


def test_buscar_material_inexistente_devuelve_none(base: BaseConocimiento):
    assert base.buscar_material("unobtainium") is None


def test_seleccionar_herramienta_barreno_por_diametro(base: BaseConocimiento):
    herramienta = base.seleccionar_herramienta(TipoFeature.BARRENO, diametro_objetivo_mm=8)
    assert herramienta.tipo == "broca"
    assert herramienta.diametro_mm == 8


def test_seleccionar_herramienta_feature_sin_match_lanza_error(base: BaseConocimiento):
    with pytest.raises(HerramientaNoDisponibleError):
        base.seleccionar_herramienta(TipoFeature.OTRO)


def test_estrategia_mastercam_para_bolsillo(base: BaseConocimiento):
    assert "Pocket" in base.estrategia_mastercam(TipoFeature.BOLSILLO)


def test_calcular_parametros_corte_taladrado_aluminio(base: BaseConocimiento):
    herramienta = base.seleccionar_herramienta(TipoFeature.BARRENO, diametro_objetivo_mm=8)
    parametros = base.calcular_parametros_corte(
        categoria_material="aluminio", tipo_feature=TipoFeature.BARRENO, herramienta=herramienta
    )
    assert parametros.rpm > 0
    assert parametros.avance_mm_min > 0
    assert parametros.herramienta_id == herramienta.id


def test_calcular_parametros_corte_roscado_usa_paso(base: BaseConocimiento):
    herramienta = base.seleccionar_herramienta(TipoFeature.BARRENO_ROSCADO)
    parametros = base.calcular_parametros_corte(
        categoria_material="acero",
        tipo_feature=TipoFeature.BARRENO_ROSCADO,
        herramienta=herramienta,
        paso_rosca_mm=1.0,
    )
    assert parametros.avance_por_vuelta_o_diente_mm == 1.0
    assert parametros.rpm > 0


def test_regla_inexistente_lanza_error(base: BaseConocimiento):
    herramienta = base.seleccionar_herramienta(TipoFeature.BARRENO, diametro_objetivo_mm=8)
    with pytest.raises(ReglaNoEncontradaError):
        base.calcular_parametros_corte(
            categoria_material="unobtainium", tipo_feature=TipoFeature.BARRENO, herramienta=herramienta
        )
