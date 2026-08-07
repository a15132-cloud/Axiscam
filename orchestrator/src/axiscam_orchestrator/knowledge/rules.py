"""Capa 5: motor de reglas explicito (tabla de decision), sin ML.

Toma decisiones de que herramienta usar, que estrategia de Mastercam aplica, y
que velocidades/avances usar, a partir de las tablas en knowledge/data/*.yaml.
Cuando el maquinista del taller corrija estos datos, se edita el YAML -- no hay
que reentrenar nada ni tocar este codigo (ver docs/ARCHITECTURE.md, Capa 5).
"""

from __future__ import annotations

import math
from importlib import resources
from pathlib import Path

import yaml

from axiscam_orchestrator.knowledge.schemas import (
    Herramienta,
    Material,
    ParametrosCorte,
    ReglaVelocidadAvance,
)
from axiscam_orchestrator.vision.schemas import TipoFeature

# Mapea cada tipo de feature (Capa 3) a la operacion de manufactura que le
# corresponde y a la estrategia de Mastercam que el orquestador debe pedir.
# Ambos mapeos son la parte "experta" mas simple de la Capa 5: se espera que el
# maquinista del taller los revise y los ajuste a como el trabaja realmente.
FEATURE_A_OPERACION: dict[TipoFeature, str] = {
    TipoFeature.BARRENO: "taladrado",
    TipoFeature.BARRENO_ROSCADO: "roscado",
    TipoFeature.CHAFLAN: "fresado_acabado",
    TipoFeature.REDONDEO: "fresado_acabado",
    TipoFeature.BOLSILLO: "fresado_desbaste",
    TipoFeature.RANURA: "fresado_desbaste",
    TipoFeature.ESCALON: "fresado_desbaste",
    TipoFeature.CONTORNO_EXTERIOR: "fresado_desbaste",
    TipoFeature.SUPERFICIE_REVOLUCION: "torneado_desbaste",
    TipoFeature.ROSCA_EXTERIOR: "torneado_acabado",
}

FEATURE_A_ESTRATEGIA_MASTERCAM: dict[TipoFeature, str] = {
    TipoFeature.BARRENO: "Drill / Peck Drill (canned cycle)",
    TipoFeature.BARRENO_ROSCADO: "Tap",
    TipoFeature.CHAFLAN: "2D Contour (herramienta de chaflan)",
    TipoFeature.REDONDEO: "2D Contour (herramienta de redondeo)",
    TipoFeature.BOLSILLO: "Dynamic Mill (Pocket)",
    TipoFeature.RANURA: "Dynamic Mill (Slot)",
    TipoFeature.ESCALON: "2D Dynamic Contour",
    TipoFeature.CONTORNO_EXTERIOR: "2D Dynamic Contour",
    TipoFeature.SUPERFICIE_REVOLUCION: "Turn Rough / Turn Finish",
    TipoFeature.ROSCA_EXTERIOR: "Turn Thread",
}


class ReglaNoEncontradaError(LookupError):
    pass


class HerramientaNoDisponibleError(LookupError):
    pass


def _default_data_dir() -> Path:
    return resources.files("axiscam_orchestrator.knowledge") / "data"


class BaseConocimiento:
    """Carga los YAML de la Capa 5 y responde las preguntas que el orquestador necesita."""

    def __init__(self, data_dir: Path | None = None):
        data_dir = data_dir or _default_data_dir()

        with open(data_dir / "materiales.yaml", encoding="utf-8") as f:
            self.materiales = [Material(**m) for m in yaml.safe_load(f)["materiales"]]

        with open(data_dir / "herramientas.yaml", encoding="utf-8") as f:
            self.herramientas = [Herramienta(**h) for h in yaml.safe_load(f)["herramientas"]]

        with open(data_dir / "velocidades_avances.yaml", encoding="utf-8") as f:
            self.reglas_corte = [
                ReglaVelocidadAvance(**r) for r in yaml.safe_load(f)["reglas"]
            ]

        self._materiales_por_id = {m.id: m for m in self.materiales}

    def buscar_material(self, id_o_nombre: str) -> Material | None:
        """Busca por id exacto o por coincidencia (case-insensitive) en el nombre."""
        if material := self._materiales_por_id.get(id_o_nombre):
            return material
        needle = id_o_nombre.strip().lower()
        for material in self.materiales:
            if needle in material.nombre.lower() or needle == material.id.lower():
                return material
        return None

    def herramientas_para_feature(
        self, tipo_feature: TipoFeature, diametro_objetivo_mm: float | None = None
    ) -> list[Herramienta]:
        candidatas = [h for h in self.herramientas if tipo_feature.value in h.aplica_a_features]
        if diametro_objetivo_mm is not None:
            con_diametro = [h for h in candidatas if h.diametro_mm is not None]
            if con_diametro:
                con_diametro.sort(key=lambda h: abs(h.diametro_mm - diametro_objetivo_mm))
                return con_diametro
        return candidatas

    def seleccionar_herramienta(
        self, tipo_feature: TipoFeature, diametro_objetivo_mm: float | None = None
    ) -> Herramienta:
        candidatas = self.herramientas_para_feature(tipo_feature, diametro_objetivo_mm)
        if not candidatas:
            raise HerramientaNoDisponibleError(
                f"No hay herramienta en la base de conocimiento para el feature '{tipo_feature.value}'. "
                "Se necesita revision humana para elegir herramienta manualmente."
            )
        return candidatas[0]

    def estrategia_mastercam(self, tipo_feature: TipoFeature) -> str:
        return FEATURE_A_ESTRATEGIA_MASTERCAM.get(
            tipo_feature, "Requiere seleccion manual de estrategia (feature no mapeado)"
        )

    def _buscar_regla(self, categoria_material: str, operacion: str) -> ReglaVelocidadAvance:
        for regla in self.reglas_corte:
            if regla.categoria_material == categoria_material and regla.operacion == operacion:
                return regla
        raise ReglaNoEncontradaError(
            f"No hay regla de velocidad/avance para material='{categoria_material}' "
            f"operacion='{operacion}'. Se necesita revision humana / agregar la regla al YAML."
        )

    def calcular_parametros_corte(
        self,
        categoria_material: str,
        tipo_feature: TipoFeature,
        herramienta: Herramienta,
        paso_rosca_mm: float | None = None,
    ) -> ParametrosCorte:
        operacion = FEATURE_A_OPERACION.get(tipo_feature)
        if operacion is None:
            raise ReglaNoEncontradaError(
                f"Feature '{tipo_feature.value}' no tiene operacion de manufactura mapeada."
            )
        regla = self._buscar_regla(categoria_material, operacion)

        diametro_mm = herramienta.diametro_mm
        if diametro_mm is None or diametro_mm <= 0:
            raise HerramientaNoDisponibleError(
                f"La herramienta '{herramienta.id}' no tiene diametro definido; "
                "no se puede calcular RPM."
            )

        vc = regla.vc_m_min.medio
        rpm = round((vc * 1000) / (math.pi * diametro_mm))

        if regla.avance_mm_diente is not None:
            flautas = herramienta.numero_flautas or 1
            avance_por_diente = regla.avance_mm_diente.medio
            avance_mm_min = round(avance_por_diente * flautas * rpm, 1)
        elif regla.avance_mm_rev is not None:
            avance_por_vuelta = (
                paso_rosca_mm if operacion == "roscado" and paso_rosca_mm else regla.avance_mm_rev.medio
            )
            avance_mm_min = round(avance_por_vuelta * rpm, 1)
        elif operacion == "roscado" and paso_rosca_mm:
            avance_por_diente = paso_rosca_mm
            avance_mm_min = round(paso_rosca_mm * rpm, 1)
        else:
            raise ReglaNoEncontradaError(
                f"Regla de '{operacion}' para '{categoria_material}' no define avance."
            )

        avance_por_vuelta_o_diente = (
            regla.avance_mm_diente.medio
            if regla.avance_mm_diente is not None
            else (paso_rosca_mm or (regla.avance_mm_rev.medio if regla.avance_mm_rev else 0.0))
        )

        return ParametrosCorte(
            operacion=operacion,
            herramienta_id=herramienta.id,
            vc_m_min=vc,
            rpm=rpm,
            avance_mm_min=avance_mm_min,
            avance_por_vuelta_o_diente_mm=avance_por_vuelta_o_diente,
            profundidad_axial_max_mm=regla.profundidad_axial_max_mm,
            profundidad_radial_pct=regla.profundidad_radial_pct,
            notas=regla.notas,
        )
