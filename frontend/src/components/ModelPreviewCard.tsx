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
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="panel w-full max-w-xl p-4"
    >
      <p className="text-[10px] font-medium uppercase tracking-wider text-[var(--muted-2)]">
        Gate 2 &middot; Modelo 3D
      </p>
      <h3 className="text-base font-semibold">Modelo exportado desde SolidWorks</h3>

      <div className="bg-blueprint mt-3 flex h-32 items-center justify-center rounded-[var(--radius-md)] border border-[var(--border)]">
        <Box size={36} strokeWidth={1.25} className="text-[var(--muted)]" />
      </div>
      <p className="mt-1.5 text-center text-[10px] text-[var(--muted-2)]">
        Preview 3D interactivo llega en Fase 2 &mdash; por ahora, el archivo exportado
      </p>

      <div className="mt-3 flex items-center justify-between rounded-[var(--radius-sm)] border border-[var(--border)] px-3 py-2 text-xs">
        <span>
          Formato: <span className="font-medium">{modelo.formato}</span>
        </span>
        <a
          href={modelo.url_descarga}
          className="flex items-center gap-1 text-[var(--accent)] hover:text-[var(--accent-hover)] hover:underline"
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
