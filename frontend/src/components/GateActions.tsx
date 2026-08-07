"use client";

import { useState } from "react";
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
        className="mt-3 flex items-center gap-2 rounded-[var(--radius-sm)] px-3 py-2 text-xs font-medium"
        style={{
          background: aprobado ? "var(--success-dim)" : "var(--danger-dim)",
          color: aprobado ? "var(--success)" : "var(--danger)",
        }}
      >
        {aprobado ? <Check size={14} /> : <X size={14} />}
        {aprobado ? "Aprobado" : "Rechazado"}
      </div>
    );
  }

  return (
    <div className="mt-3 space-y-2">
      {mostrarRechazo ? (
        <textarea
          value={comentario}
          onChange={(e) => setComentario(e.target.value)}
          placeholder="Que esta mal? (para que el agente lo corrija)"
          rows={2}
          className="w-full resize-none rounded-[var(--radius-sm)] border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-xs outline-none focus:border-[var(--accent)]"
        />
      ) : (
        <input
          value={comentario}
          onChange={(e) => setComentario(e.target.value)}
          placeholder={placeholderComentario}
          className="w-full rounded-[var(--radius-sm)] border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-xs outline-none focus:border-[var(--accent)]"
        />
      )}
      <div className="flex gap-2">
        <button
          disabled={cargando}
          onClick={() => onDecidir(true, comentario || undefined)}
          className="flex flex-1 items-center justify-center gap-1.5 rounded-[var(--radius-sm)] bg-[var(--accent)] px-3 py-2 text-xs font-medium text-white transition-colors hover:bg-[var(--accent-hover)] disabled:opacity-50"
        >
          {cargando ? <Loader2 size={14} className="animate-spin-slow" /> : <Check size={14} />}
          {textoAprobar}
        </button>
        <button
          disabled={cargando}
          onClick={() => (mostrarRechazo ? onDecidir(false, comentario || undefined) : setMostrarRechazo(true))}
          className="flex items-center justify-center gap-1.5 rounded-[var(--radius-sm)] border border-[var(--border)] px-3 py-2 text-xs font-medium text-[var(--muted)] transition-colors hover:border-[var(--danger)] hover:text-[var(--danger)] disabled:opacity-50"
        >
          <X size={14} />
          {mostrarRechazo ? "Confirmar rechazo" : "Rechazar"}
        </button>
      </div>
    </div>
  );
}
