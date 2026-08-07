"use client";

import { motion } from "framer-motion";
import { Check } from "lucide-react";
import type { EstadoJob } from "@/lib/types";

const PASOS: { estados: EstadoJob[]; label: string }[] = [
  { estados: ["extrayendo_plano"], label: "Leyendo plano" },
  { estados: ["pendiente_confirmacion_plano"], label: "Confirmar datos" },
  { estados: ["modelando_solidworks"], label: "Modelo 3D" },
  { estados: ["pendiente_confirmacion_modelo"], label: "Confirmar modelo" },
  { estados: ["generando_maquinado_mastercam"], label: "Maquinado" },
  { estados: ["pendiente_confirmacion_gcode"], label: "Confirmar G-code" },
  { estados: ["completado"], label: "Listo" },
];

function pasoActivo(estado: EstadoJob): number {
  const idx = PASOS.findIndex((p) => p.estados.includes(estado));
  return idx === -1 ? 0 : idx;
}

export function StatusTimeline({ estado }: { estado: EstadoJob }) {
  const activo = pasoActivo(estado);
  const esError = estado === "error";

  return (
    <div className="flex w-full items-center gap-1 overflow-x-auto px-1 py-3">
      {PASOS.map((paso, i) => {
        const completado = i < activo || estado === "completado";
        const esActual = i === activo && estado !== "completado";
        return (
          <div key={paso.label} className="flex flex-1 items-center gap-1 last:flex-none">
            <div className="flex flex-col items-center gap-1.5">
              <motion.div
                initial={false}
                animate={{
                  backgroundColor: esError && esActual ? "var(--danger)" : completado ? "var(--accent)" : esActual ? "var(--accent-soft)" : "var(--border)",
                  scale: esActual ? 1.15 : 1,
                }}
                className="relative flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-semibold text-white"
              >
                {completado ? <Check size={14} /> : i + 1}
                {esActual && !esError && (
                  <motion.span
                    className="absolute inset-0 rounded-full border-2 border-[var(--accent-bright)]"
                    animate={{ scale: [1, 1.6], opacity: [0.7, 0] }}
                    transition={{ duration: 1.4, repeat: Infinity, ease: "easeOut" }}
                  />
                )}
              </motion.div>
              <span
                className={`hidden text-center text-[10px] leading-tight sm:block ${
                  esActual ? "text-[var(--foreground)]" : "text-[var(--muted)]"
                }`}
                style={{ maxWidth: 64 }}
              >
                {paso.label}
              </span>
            </div>
            {i < PASOS.length - 1 && (
              <div className="h-0.5 flex-1 overflow-hidden rounded-full bg-[var(--border)]">
                <motion.div
                  className="h-full bg-[var(--accent)]"
                  initial={false}
                  animate={{ width: completado ? "100%" : "0%" }}
                  transition={{ duration: 0.5, ease: "easeInOut" }}
                />
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
