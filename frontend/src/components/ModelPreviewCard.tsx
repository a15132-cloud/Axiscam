"use client";

import { motion } from "framer-motion";
import { Box, Download } from "lucide-react";
import type { ExportarModeloResult } from "@/lib/types";
import { GateActions } from "./GateActions";

interface Props {
  modelo: ExportarModeloResult;
  onDecidir: (aprobado: boolean, comentario?: string) => void;
  cargando: boolean;
  resuelto: boolean;
  aprobado?: boolean;
}

export function ModelPreviewCard({ modelo, onDecidir, cargando, resuelto, aprobado }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.35 }}
      className="glass-card w-full max-w-xl rounded-2xl p-4"
    >
      <p className="text-xs uppercase tracking-wide text-[var(--muted)]">Gate 2 &middot; Modelo 3D</p>
      <h3 className="text-base font-semibold">Modelo exportado desde SolidWorks</h3>

      <motion.div
        className="mt-3 flex h-36 items-center justify-center rounded-xl border border-[var(--border)] bg-[var(--background)]"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
        <motion.div
          animate={{ rotateY: [0, 360] }}
          transition={{ duration: 8, repeat: Infinity, ease: "linear" }}
          style={{ transformStyle: "preserve-3d" }}
        >
          <Box size={48} className="text-[var(--accent)]" strokeWidth={1.5} />
        </motion.div>
      </motion.div>
      <p className="mt-1.5 text-center text-[10px] text-[var(--muted)]">
        Preview 3D interactivo llega en Fase 2 &mdash; por ahora, el archivo exportado
      </p>

      <div className="mt-3 flex items-center justify-between rounded-lg bg-[var(--background)] px-3 py-2 text-xs">
        <span>
          Formato: <span className="font-medium">{modelo.formato}</span>
        </span>
        <a
          href={modelo.url_descarga}
          className="flex items-center gap-1 text-[var(--accent-bright)] hover:underline"
        >
          <Download size={12} /> Descargar
        </a>
      </div>

      <GateActions
        onDecidir={onDecidir}
        cargando={cargando}
        resuelto={resuelto}
        aprobado={aprobado}
        textoAprobar="Aprobar y pasar a Mastercam"
        placeholderComentario="Ej. agrega un redondeo en las aristas exteriores..."
      />
    </motion.div>
  );
}
