"""Modelos tipados para la base de conocimiento (Capa 5) y su output de calculo."""

from __future__ import annotations

from pydantic import BaseModel


class Material(BaseModel):
    id: str
    nombre: str
    categoria: str
    dureza_hb: float | None = None
    maquinabilidad_pct: float | None = None
    notas: str | None = None


class Herramienta(BaseModel):
    id: str
    tipo: str
    material_herramienta: str
    diametro_mm: float | None = None
    radio_mm: float | None = None
    angulo_deg: float | None = None
    numero_flautas: int | None = None
    recubrimiento: str | None = None
    designacion: str | None = None
    insertos: str | None = None
    aplica_a_features: list[str] = []
    notas: str | None = None


class RangoValor(BaseModel):
    min: float
    medio: float
    max: float


class ReglaVelocidadAvance(BaseModel):
    categoria_material: str
    operacion: str
    vc_m_min: RangoValor
    avance_mm_diente: RangoValor | None = None
    avance_mm_rev: RangoValor | None = None
    profundidad_axial_max_mm: float | None = None
    profundidad_radial_pct: float | None = None
    notas: str | None = None


class ParametrosCorte(BaseModel):
    operacion: str
    herramienta_id: str
    vc_m_min: float
    rpm: int
    avance_mm_min: float
    avance_por_vuelta_o_diente_mm: float
    profundidad_axial_max_mm: float | None = None
    profundidad_radial_pct: float | None = None
    fuente: str = "base_de_conocimiento_no_validada"
    notas: str | None = None


class RecomendacionMaquinado(BaseModel):
    """Lo que el orquestador arma antes de llamar a generar_trayectoria_mastercam."""

    tipo_feature: str
    estrategia_mastercam: str
    herramienta: Herramienta
    parametros_corte: ParametrosCorte
    requiere_revision_experto: bool = False
    razon_revision: str | None = None
