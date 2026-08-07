// Tipos espejo de orchestrator/src/axiscam_orchestrator/api/schemas.py y
// vision/schemas.py -- mantenerlos en sync si el backend cambia de forma.

export type NivelConfianza = "alta" | "media" | "baja";

export type EstadoJob =
  | "esperando_plano"
  | "extrayendo_plano"
  | "pendiente_confirmacion_plano"
  | "modelando_solidworks"
  | "pendiente_confirmacion_modelo"
  | "generando_maquinado_mastercam"
  | "pendiente_confirmacion_gcode"
  | "completado"
  | "error";

export interface Posicion2D {
  x_mm: number;
  y_mm: number;
}

export interface AnotacionGDT {
  tipo: string;
  valor_mm: number;
  datum_referencia: string | null;
  aplica_a: string;
  confianza: NivelConfianza;
}

export interface Feature {
  tipo: string;
  descripcion: string;
  parametros: Record<string, number | string>;
  posicion: Posicion2D | null;
  cantidad: number;
  tolerancia_mm: number | null;
  gdt: AnotacionGDT[];
  confianza: NivelConfianza;
}

export interface Dimensiones {
  largo_mm: number | null;
  ancho_mm: number | null;
  espesor_mm: number | null;
  diametro_mm: number | null;
  longitud_mm: number | null;
  tolerancia_general_mm: number | null;
}

export interface DatosCajetin {
  numero_plano: string | null;
  revision: string | null;
  escala: string | null;
  proyeccion: string | null;
  dibujado_por: string | null;
  fecha: string | null;
  unidades: string;
}

export interface PiezaExtraida {
  pieza: string;
  material: string | null;
  dimensiones: Dimensiones;
  features: Feature[];
  acabado_superficial: string | null;
  cantidad: number;
  cajetin: DatosCajetin;
  notas_adicionales: string[];
  confianza_general: NivelConfianza;
  campos_para_revisar: string[];
}

export interface ExportarModeloResult {
  archivo_id: string;
  formato: string;
  url_descarga: string;
  url_preview_3d: string | null;
}

export interface SimulacionResult {
  simulacion_id: string;
  url_video_preview: string | null;
  colisiones_detectadas: boolean;
  tiempo_ciclo_estimado_min: number;
  resumen: string;
}

export interface GCodeResult {
  gcode_id: string;
  postprocesador: string;
  url_descarga: string;
  numero_lineas: number;
  preview: string;
}

export interface Aprobacion {
  aprobado: boolean;
  en: string;
  comentario: string | null;
}

export interface JobDetalle {
  id: string;
  estado: EstadoJob;
  pieza_extraida: PiezaExtraida | null;
  archivo_modelo: ExportarModeloResult | null;
  simulacion: SimulacionResult | null;
  gcode: GCodeResult | null;
  log_eventos: string[];
  aprobacion_plano: Aprobacion | null;
  aprobacion_modelo: Aprobacion | null;
  aprobacion_gcode: Aprobacion | null;
}
