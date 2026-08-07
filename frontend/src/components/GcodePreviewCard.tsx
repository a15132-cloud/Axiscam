"use client";

import { motion } from "framer-motion";
import { ShieldAlert, CheckCircle2, Clock, Download, Code2 } from "lucide-react";
import type { SimulacionResult, GCodeResult } from "@/lib/types";
import { GateActions } from "./GateActions";

interface Props {
  simulacion: SimulacionResult;
  gcode: GCodeResult | null;
  onDecidir: (aprobado: boolean, comentario?: string) => void;
  cargando: boolean;
  resuelto: boolean;
  aprobado?: boolean;
}

export function GcodePreviewCard({ simulacion, gcode, onDecidir, cargando, resuelto, aprobado }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.35 }}
      className="glass-card w-full max-w-xl rounded-2xl p-4"
    >
      <p className="text-xs uppercase tracking-wide text-[var(--muted)]">Gate 3 &middot; Simulacion de maquinado</p>
      <h3 className="text-base font-semibold">Ultima confirmacion antes de la maquina fisica</h3>

      <div className="mt-3 grid grid-cols-2 gap-2">
        <div
          className={`flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium ${
            simulacion.colisiones_detectadas
              ? "bg-[var(--danger)]/10 text-[var(--danger)]"
              : "bg-[var(--success)]/10 text-[var(--success)]"
          }`}
        >
          {simulacion.colisiones_detectadas ? <ShieldAlert size={14} /> : <CheckCircle2 size={14} />}
          {simulacion.colisiones_detectadas ? "Colision detectada" : "Sin colisiones"}
        </div>
        <div className="flex items-center gap-2 rounded-lg bg-[var(--background)] px-3 py-2 text-xs">
          <Clock size={14} className="text-[var(--accent-bright)]" />
          {simulacion.tiempo_ciclo_estimado_min} min de ciclo
        </div>
      </div>

      <p className="mt-2 text-xs text-[var(--muted)]">{simulacion.resumen}</p>

      {gcode && (
        <div className="mt-3">
          <p className="mb-1 flex items-center gap-1 text-xs font-medium text-[var(--muted)]">
            <Code2 size={12} /> Codigo G ({gcode.postprocesador}, {gcode.numero_lineas} lineas)
          </p>
          <pre className="max-h-40 overflow-auto rounded-lg bg-black/40 p-3 text-[11px] leading-relaxed text-[var(--accent-bright)]">
            {gcode.preview}
          </pre>
          <a
            href={gcode.url_descarga}
            className="mt-1.5 flex w-fit items-center gap-1 text-xs text-[var(--accent-bright)] hover:underline"
          >
            <Download size={12} /> Descargar .nc
          </a>
        </div>
      )}

      {simulacion.colisiones_detectadas && (
        <div className="mt-3 flex items-start gap-1.5 rounded-lg bg-[var(--danger)]/10 px-2.5 py-2 text-xs text-[var(--danger)]">
          <ShieldAlert size={13} className="mt-0.5 shrink-0" />
          Se detecto una posible colision en la simulacion. No apruebes sin que un experto la revise.
        </div>
      )}

      <GateActions
        onDecidir={onDecidir}
        cargando={cargando}
        resuelto={resuelto}
        aprobado={aprobado}
        textoAprobar="Aprobar y exportar codigo G final"
        placeholderComentario="Postprocesador/maquina destino (ej. haas_vf2_mill)..."
      />
    </motion.div>
  );
}
