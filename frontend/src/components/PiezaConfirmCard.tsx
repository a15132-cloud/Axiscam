"use client";

import { motion } from "framer-motion";
import { AlertTriangle, Ruler, Layers } from "lucide-react";
import type { PiezaExtraida, NivelConfianza } from "@/lib/types";
import { GateActions } from "./GateActions";

const COLOR_CONFIANZA: Record<NivelConfianza, string> = {
  alta: "text-[var(--success)] bg-[var(--success)]/10",
  media: "text-[var(--warning)] bg-[var(--warning)]/10",
  baja: "text-[var(--danger)] bg-[var(--danger)]/10",
};

function Badge({ nivel }: { nivel: NivelConfianza }) {
  return (
    <span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide ${COLOR_CONFIANZA[nivel]}`}>
      confianza {nivel}
    </span>
  );
}

interface Props {
  pieza: PiezaExtraida;
  onDecidir: (aprobado: boolean, comentario?: string) => void;
  cargando: boolean;
  resuelto: boolean;
  aprobado?: boolean;
}

export function PiezaConfirmCard({ pieza, onDecidir, cargando, resuelto, aprobado }: Props) {
  const dims = Object.entries(pieza.dimensiones).filter(([, v]) => v !== null && v !== undefined);

  return (
    <motion.div
      initial={{ opacity: 0, y: 12, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.35 }}
      className="glass-card w-full max-w-xl rounded-2xl p-4"
    >
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="text-xs uppercase tracking-wide text-[var(--muted)]">Gate 1 &middot; Plano extraido</p>
          <h3 className="text-base font-semibold">{pieza.pieza}</h3>
        </div>
        <Badge nivel={pieza.confianza_general} />
      </div>

      {pieza.material && (
        <p className="mt-2 text-sm">
          Material: <span className="font-medium">{pieza.material}</span>
        </p>
      )}

      {dims.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-[var(--muted)]">
          <Ruler size={12} className="mt-0.5" />
          {dims.map(([k, v]) => (
            <span key={k}>
              {k.replace(/_mm$/, "")}: <span className="text-[var(--foreground)]">{String(v)}mm</span>
            </span>
          ))}
        </div>
      )}

      {pieza.features.length > 0 && (
        <div className="mt-3">
          <p className="mb-1.5 flex items-center gap-1 text-xs font-medium text-[var(--muted)]">
            <Layers size={12} /> Features ({pieza.features.length})
          </p>
          <ul className="space-y-1">
            {pieza.features.map((f, i) => (
              <motion.li
                key={i}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.05 * i }}
                className="flex items-center justify-between rounded-lg bg-[var(--background)] px-2.5 py-1.5 text-xs"
              >
                <span>
                  <span className="font-medium">{f.tipo}</span> &mdash; {f.descripcion}
                </span>
                <Badge nivel={f.confianza} />
              </motion.li>
            ))}
          </ul>
        </div>
      )}

      {pieza.campos_para_revisar.length > 0 && (
        <div className="mt-3 flex items-start gap-1.5 rounded-lg bg-[var(--warning)]/10 px-2.5 py-2 text-xs text-[var(--warning)]">
          <AlertTriangle size={13} className="mt-0.5 shrink-0" />
          <span>Revisa con cuidado: {pieza.campos_para_revisar.join(", ")}</span>
        </div>
      )}

      <GateActions
        onDecidir={onDecidir}
        cargando={cargando}
        resuelto={resuelto}
        aprobado={aprobado}
        textoAprobar="Confirmar y modelar en SolidWorks"
        placeholderComentario="Ej. usa aluminio 6061, tolerancia estandar..."
      />
    </motion.div>
  );
}
