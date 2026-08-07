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
    <div className="panel-flat flex w-full items-center gap-1 overflow-x-auto px-3 py-3">
      {PASOS.map((paso, i) => {
        const completado = i < activo || estado === "completado";
        const esActual = i === activo && estado !== "completado";
        return (
          <div key={paso.label} className="flex flex-1 items-center gap-1 last:flex-none">
            <div className="flex flex-col items-center gap-1.5">
              <div
                className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-[11px] font-medium transition-colors"
                style={{
                  borderColor: esError && esActual ? "var(--danger)" : completado || esActual ? "var(--accent)" : "var(--border-strong)",
                  background: completado ? "var(--accent)" : "transparent",
                  color: completado ? "#fff" : esActual ? "var(--accent)" : "var(--muted-2)",
                }}
              >
                {completado ? <Check size={12} /> : i + 1}
              </div>
              <span
                className={`hidden text-center text-[10px] leading-tight sm:block ${
                  esActual ? "text-[var(--foreground)]" : "text-[var(--muted-2)]"
                }`}
                style={{ maxWidth: 64 }}
              >
                {paso.label}
              </span>
            </div>
            {i < PASOS.length - 1 && (
              <div className="h-px flex-1 bg-[var(--border)]">
                <motion.div
                  className="h-px bg-[var(--accent)]"
                  initial={false}
                  animate={{ width: completado ? "100%" : "0%" }}
                  transition={{ duration: 0.4, ease: "easeInOut" }}
                />
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
