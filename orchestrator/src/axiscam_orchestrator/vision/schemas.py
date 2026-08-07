"""Contrato estructurado para lo que la Capa 3 (vision) extrae de un plano.

Este es el "output" obligatorio de la extraccion: JSON tipado, nunca texto libre.
Se disena para cubrir piezas prismaticas simples (el caso mas comun) y piezas de
torneado/revolucion, sin comprometerse a un tipo de pieza especifico, ya que el
agente debe poder manejar "todo tipo de piezas" que suba un taller.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class NivelConfianza(str, Enum):
    ALTA = "alta"
    MEDIA = "media"
    BAJA = "baja"


class TipoFeature(str, Enum):
    BARRENO = "barreno"
    BARRENO_ROSCADO = "barreno_roscado"
    CHAFLAN = "chaflan"
    REDONDEO = "redondeo"
    BOLSILLO = "bolsillo"
    RANURA = "ranura"
    ESCALON = "escalon"
    CONTORNO_EXTERIOR = "contorno_exterior"
    SUPERFICIE_REVOLUCION = "superficie_revolucion"
    ROSCA_EXTERIOR = "rosca_exterior"
    OTRO = "otro"


class TipoToleranciaGDT(str, Enum):
    """Simbolos de tolerancia geometrica, ISO 1101 / ASME Y14.5."""

    PLANITUD = "planitud"
    RECTITUD = "rectitud"
    CIRCULARIDAD = "circularidad"
    CILINDRICIDAD = "cilindricidad"
    PARALELISMO = "paralelismo"
    PERPENDICULARIDAD = "perpendicularidad"
    ANGULARIDAD = "angularidad"
    POSICION = "posicion"
    CONCENTRICIDAD = "concentricidad"
    SIMETRIA = "simetria"
    CIRCULAR_RUNOUT = "runout_circular"
    TOTAL_RUNOUT = "runout_total"
    PERFIL_LINEA = "perfil_de_linea"
    PERFIL_SUPERFICIE = "perfil_de_superficie"


class Posicion2D(BaseModel):
    x_mm: float
    y_mm: float


class AnotacionGDT(BaseModel):
    tipo: TipoToleranciaGDT
    valor_mm: float
    datum_referencia: str | None = Field(
        default=None, description="Letra(s) de datum referenciadas, ej. 'A', 'A-B'"
    )
    aplica_a: str = Field(description="A que elemento de la pieza aplica, en lenguaje simple")
    confianza: NivelConfianza = NivelConfianza.MEDIA


class Feature(BaseModel):
    tipo: TipoFeature
    descripcion: str = Field(description="Descripcion corta en lenguaje natural del feature")
    parametros: dict[str, float | str] = Field(
        default_factory=dict,
        description=(
            "Parametros geometricos segun el tipo: diametro_mm, profundidad_mm, "
            "radio_mm, angulo_deg, paso_rosca, ancho_mm, etc."
        ),
    )
    posicion: Posicion2D | None = None
    cantidad: int = Field(default=1, ge=1)
    tolerancia_mm: float | None = None
    gdt: list[AnotacionGDT] = Field(default_factory=list)
    confianza: NivelConfianza = NivelConfianza.MEDIA


class Dimensiones(BaseModel):
    """Dimensiones globales del stock/pieza. Los campos que no apliquen quedan None."""

    largo_mm: float | None = None
    ancho_mm: float | None = None
    espesor_mm: float | None = None
    diametro_mm: float | None = None
    longitud_mm: float | None = None
    tolerancia_general_mm: float | None = Field(
        default=None, description="Tolerancia general del plano si no se especifica por feature"
    )


class DatosCajetin(BaseModel):
    """Lo leido directamente del title block del plano."""

    numero_plano: str | None = None
    revision: str | None = None
    escala: str | None = None
    proyeccion: str | None = Field(default=None, description="'primer_angulo' o 'tercer_angulo'")
    dibujado_por: str | None = None
    fecha: str | None = None
    unidades: str = Field(default="mm")


class PiezaExtraida(BaseModel):
    """El JSON completo que se muestra al usuario para confirmacion (gate 1 de Capa 6)."""

    pieza: str = Field(description="Nombre/identificador corto de la pieza")
    material: str | None = Field(default=None, description="Ej. 'Aluminio 6061', 'Acero 1018'")
    dimensiones: Dimensiones
    features: list[Feature] = Field(default_factory=list)
    acabado_superficial: str | None = None
    cantidad: int = Field(default=1, ge=1)
    cajetin: DatosCajetin = Field(default_factory=DatosCajetin)
    notas_adicionales: list[str] = Field(default_factory=list)
    confianza_general: NivelConfianza = NivelConfianza.MEDIA
    campos_para_revisar: list[str] = Field(
        default_factory=list,
        description="Rutas/nombres de campos que el modelo marco con confianza baja/media y el humano deberia revisar con cuidado",
    )

    def requiere_revision_cuidadosa(self) -> bool:
        return self.confianza_general != NivelConfianza.ALTA or bool(self.campos_para_revisar)
