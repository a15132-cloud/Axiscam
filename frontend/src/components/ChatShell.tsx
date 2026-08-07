"use client";

import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { AlertCircle, Loader2, RotateCcw, Send } from "lucide-react";
import type { JobDetalle } from "@/lib/types";
import {
  AxiscamApiError,
  confirmarGcode,
  confirmarModelo,
  confirmarPlano,
  crearJob,
  enviarMensaje,
} from "@/lib/api";
import { FileDrop } from "./FileDrop";
import { MessageBubble } from "./MessageBubble";
import { StatusTimeline } from "./StatusTimeline";
import { PiezaConfirmCard } from "./PiezaConfirmCard";
import { ModelPreviewCard } from "./ModelPreviewCard";
import { GcodePreviewCard } from "./GcodePreviewCard";

interface SubidaInfo {
  nombreArchivo: string;
  instrucciones: string;
}

export function ChatShell() {
  const [job, setJob] = useState<JobDetalle | null>(null);
  const [subida, setSubida] = useState<SubidaInfo | null>(null);
  const [cargandoInicial, setCargandoInicial] = useState(false);
  const [cargandoGate, setCargandoGate] = useState<null | "gate1" | "gate2" | "gate3">(null);
  const [error, setError] = useState<string | null>(null);
  const [mensajeLibre, setMensajeLibre] = useState("");
  const [enviandoMensaje, setEnviandoMensaje] = useState(false);

  async function handleSubirPlano(file: File, instrucciones: string) {
    setError(null);
    setCargandoInicial(true);
    try {
      const nuevoJob = await crearJob(file, instrucciones);
      setSubida({ nombreArchivo: file.name, instrucciones });
      setJob(nuevoJob);
    } catch (e) {
      setError(e instanceof AxiscamApiError ? e.message : "No se pudo analizar el plano.");
    } finally {
      setCargandoInicial(false);
    }
  }

  async function handleGate1(aprobado: boolean, comentario?: string) {
    if (!job) return;
    setError(null);
    setCargandoGate("gate1");
    try {
      setJob(await confirmarPlano(job.id, aprobado, comentario));
    } catch (e) {
      setError(e instanceof AxiscamApiError ? e.message : "Error confirmando el plano.");
    } finally {
      setCargandoGate(null);
    }
  }

  async function handleGate2(aprobado: boolean, comentario?: string) {
    if (!job) return;
    setError(null);
    setCargandoGate("gate2");
    try {
      setJob(await confirmarModelo(job.id, aprobado, comentario));
    } catch (e) {
      setError(e instanceof AxiscamApiError ? e.message : "Error confirmando el modelo.");
    } finally {
      setCargandoGate(null);
    }
  }

  async function handleGate3(aprobado: boolean, comentario?: string) {
    if (!job) return;
    setError(null);
    setCargandoGate("gate3");
    try {
      setJob(await confirmarGcode(job.id, aprobado, comentario));
    } catch (e) {
      setError(e instanceof AxiscamApiError ? e.message : "Error confirmando la simulacion.");
    } finally {
      setCargandoGate(null);
    }
  }

  async function handleEnviarMensaje() {
    if (!job || !mensajeLibre.trim()) return;
    setError(null);
    setEnviandoMensaje(true);
    const texto = mensajeLibre;
    setMensajeLibre("");
    try {
      setJob(await enviarMensaje(job.id, texto));
    } catch (e) {
      setError(e instanceof AxiscamApiError ? e.message : "Error enviando el mensaje.");
    } finally {
      setEnviandoMensaje(false);
    }
  }

  function reiniciar() {
    setJob(null);
    setSubida(null);
    setError(null);
  }

  const gate1Rechazado = job?.aprobacion_plano?.aprobado === false;
  const puedeChatearLibre =
    job && job.estado !== "completado" && job.estado !== "esperando_plano" && job.estado !== "error";

  return (
    <div className="flex w-full flex-1 flex-col gap-4">
      {!job && <FileDrop onSubmit={handleSubirPlano} cargando={cargandoInicial} />}

      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="flex items-center gap-2 rounded-[var(--radius-sm)] px-3 py-2 text-xs"
            style={{ background: "var(--danger-dim)", color: "var(--danger)" }}
          >
            <AlertCircle size={14} /> {error}
          </motion.div>
        )}
      </AnimatePresence>

      {job && (
        <div className="flex flex-col gap-4">
          <StatusTimeline estado={job.estado} />

          {subida && (
            <MessageBubble from="usuario">
              Subi <strong>{subida.nombreArchivo}</strong>
              {subida.instrucciones ? ` — ${subida.instrucciones}` : ""}
            </MessageBubble>
          )}

          {job.pieza_extraida && (
            <PiezaConfirmCard
              pieza={job.pieza_extraida}
              onDecidir={handleGate1}
              cargando={cargandoGate === "gate1"}
              resuelto={job.aprobacion_plano != null}
              aprobado={job.aprobacion_plano?.aprobado}
            />
          )}

          {gate1Rechazado && (
            <div className="flex flex-col items-start gap-2">
              <MessageBubble from="sistema">
                Plano rechazado. Sube una version corregida para volver a intentarlo.
              </MessageBubble>
              <button
                onClick={reiniciar}
                className="flex items-center gap-1.5 rounded-[var(--radius-sm)] border border-[var(--border)] px-3 py-1.5 text-xs text-[var(--muted)] hover:text-[var(--foreground)]"
              >
                <RotateCcw size={13} /> Subir otro plano
              </button>
            </div>
          )}

          {job.archivo_modelo && (
            <ModelPreviewCard
              modelo={job.archivo_modelo}
              onDecidir={handleGate2}
              cargando={cargandoGate === "gate2"}
              resuelto={job.aprobacion_modelo != null && job.estado !== "modelando_solidworks"}
              aprobado={job.aprobacion_modelo?.aprobado}
            />
          )}

          {job.simulacion && (
            <GcodePreviewCard
              simulacion={job.simulacion}
              gcode={job.gcode}
              onDecidir={handleGate3}
              cargando={cargandoGate === "gate3"}
              resuelto={job.estado === "completado"}
              aprobado={job.aprobacion_gcode?.aprobado}
            />
          )}

          {job.estado === "completado" && (
            <MessageBubble from="sistema">
              Job completado. El codigo G ya se genero con aprobacion humana en los 3 puntos criticos.
            </MessageBubble>
          )}

          {(job.estado === "modelando_solidworks" || job.estado === "generando_maquinado_mastercam") && (
            <div className="flex items-center gap-2 px-1 text-xs text-[var(--muted)]">
              <Loader2 size={13} className="animate-spin-slow" />
              Procesando...
            </div>
          )}

          {job.log_eventos.length > 0 && (
            <details className="panel-flat px-3 py-2 text-xs text-[var(--muted)]">
              <summary className="cursor-pointer select-none">Ver bitacora del agente ({job.log_eventos.length})</summary>
              <ul className="mt-2 space-y-1 font-mono text-[10px]">
                {job.log_eventos.map((linea, i) => (
                  <li key={i}>{linea}</li>
                ))}
              </ul>
            </details>
          )}

          {puedeChatearLibre && (
            <div className="flex items-center gap-2">
              <input
                value={mensajeLibre}
                onChange={(e) => setMensajeLibre(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleEnviarMensaje()}
                placeholder="Enviar una instruccion o correccion al agente..."
                className="flex-1 rounded-[var(--radius-sm)] border border-[var(--border)] bg-[var(--panel)] px-3 py-2 text-sm outline-none focus:border-[var(--accent)]"
              />
              <button
                disabled={enviandoMensaje || !mensajeLibre.trim()}
                onClick={handleEnviarMensaje}
                className="flex h-9 w-9 items-center justify-center rounded-[var(--radius-sm)] bg-[var(--accent)] text-white transition-colors hover:bg-[var(--accent-hover)] disabled:opacity-40"
              >
                <Send size={15} />
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
