"use client";

import { motion } from "framer-motion";
import { AlertTriangle, Ruler, Layers } from "lucide-react";
import type { PiezaExtraida, NivelConfianza } from "@/lib/types";
import { GateActions } from "./GateActions";

const ESTILO_CONFIANZA: Record<NivelConfianza, { bg: string; color: string }> = {
  alta: { bg: "var(--success-dim)", color: "var(--success)" },
  media: { bg: "var(--warning-dim)", color: "var(--warning)" },
  baja: { bg: "var(--danger-dim)", color: "var(--danger)" },
};

function Badge({ nivel }: { nivel: NivelConfianza }) {
  const estilo = ESTILO_CONFIANZA[nivel];
  return (
    <span
      className="rounded-[var(--radius-sm)] px-2 py-0.5 text-[10px] font-medium uppercase tracking-wide"
      style={{ background: estilo.bg, color: estilo.color }}
    >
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
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="panel w-full max-w-xl p-4"
    >
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="text-[10px] font-medium uppercase tracking-wider text-[var(--muted-2)]">
            Gate 1 &middot; Plano extraido
          </p>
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
        <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-[var(--muted)]">
          <Ruler size={12} />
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
              <li
                key={i}
                className="flex items-center justify-between rounded-[var(--radius-sm)] border border-[var(--border)] px-2.5 py-1.5 text-xs"
              >
                <span>
                  <span className="font-medium">{f.tipo}</span> &mdash; {f.descripcion}
                </span>
                <Badge nivel={f.confianza} />
              </li>
            ))}
          </ul>
        </div>
      )}

      {pieza.campos_para_revisar.length > 0 && (
        <div
          className="mt-3 flex items-start gap-1.5 rounded-[var(--radius-sm)] px-2.5 py-2 text-xs"
          style={{ background: "var(--warning-dim)", color: "var(--warning)" }}
        >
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
