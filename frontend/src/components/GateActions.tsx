"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Check, X, Loader2 } from "lucide-react";

interface GateActionsProps {
  onDecidir: (aprobado: boolean, comentario?: string) => void;
  cargando: boolean;
  resuelto: boolean;
  aprobado?: boolean;
  placeholderComentario?: string;
  textoAprobar?: string;
}

export function GateActions({
  onDecidir,
  cargando,
  resuelto,
  aprobado,
  placeholderComentario = "Instrucciones adicionales (opcional)...",
  textoAprobar = "Aprobar",
}: GateActionsProps) {
  const [comentario, setComentario] = useState("");
  const [mostrarRechazo, setMostrarRechazo] = useState(false);

  if (resuelto) {
    return (
      <div
        className={`mt-3 flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium ${
          aprobado ? "bg-[var(--success)]/10 text-[var(--success)]" : "bg-[var(--danger)]/10 text-[var(--danger)]"
        }`}
      >
        {aprobado ? <Check size={14} /> : <X size={14} />}
        {aprobado ? "Aprobado" : "Rechazado"}
      </div>
    );
  }

  return (
    <div className="mt-3 space-y-2">
      {mostrarRechazo && (
        <motion.textarea
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: "auto" }}
          value={comentario}
          onChange={(e) => setComentario(e.target.value)}
          placeholder="Que esta mal? (para que el agente lo corrija)"
          rows={2}
          className="w-full resize-none rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-xs outline-none focus:border-[var(--accent)]"
        />
      )}
      {!mostrarRechazo && (
        <input
          value={comentario}
          onChange={(e) => setComentario(e.target.value)}
          placeholder={placeholderComentario}
          className="w-full rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-xs outline-none focus:border-[var(--accent)]"
        />
      )}
      <div className="flex gap-2">
        <motion.button
          whileHover={{ scale: 1.03 }}
          whileTap={{ scale: 0.97 }}
          disabled={cargando}
          onClick={() => onDecidir(true, comentario || undefined)}
          className="flex flex-1 items-center justify-center gap-1.5 rounded-lg bg-[var(--accent)] px-3 py-2 text-xs font-medium text-white disabled:opacity-50"
        >
          {cargando ? <Loader2 size={14} className="animate-spin" /> : <Check size={14} />}
          {textoAprobar}
        </motion.button>
        <motion.button
          whileHover={{ scale: 1.03 }}
          whileTap={{ scale: 0.97 }}
          disabled={cargando}
          onClick={() => (mostrarRechazo ? onDecidir(false, comentario || undefined) : setMostrarRechazo(true))}
          className="flex items-center justify-center gap-1.5 rounded-lg border border-[var(--border)] px-3 py-2 text-xs font-medium text-[var(--muted)] hover:text-[var(--danger)] disabled:opacity-50"
        >
          <X size={14} />
          {mostrarRechazo ? "Confirmar rechazo" : "Rechazar"}
        </motion.button>
      </div>
    </div>
  );
}
