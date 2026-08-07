"use client";

import { useCallback, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { UploadCloud, FileText, X, Loader2, ArrowRight } from "lucide-react";

interface FileDropProps {
  onSubmit: (file: File, instrucciones: string) => void;
  cargando: boolean;
}

const TIPOS_ACEPTADOS = [".pdf", ".png", ".jpg", ".jpeg", ".webp"];

export function FileDrop({ onSubmit, cargando }: FileDropProps) {
  const [file, setFile] = useState<File | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [instrucciones, setInstrucciones] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFiles = useCallback((files: FileList | null) => {
    if (files && files[0]) setFile(files[0]);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="glass-card w-full rounded-2xl p-5 sm:p-6"
    >
      <label
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          handleFiles(e.dataTransfer.files);
        }}
        className={`flex cursor-pointer flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed px-6 py-10 text-center transition-colors ${
          dragOver ? "border-[var(--accent-bright)] bg-[var(--accent-soft)]/10" : "border-[var(--border)]"
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept={TIPOS_ACEPTADOS.join(",")}
          className="hidden"
          onChange={(e) => handleFiles(e.target.files)}
        />
        <AnimatePresence mode="wait">
          {file ? (
            <motion.div
              key="file"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              className="flex items-center gap-2 rounded-lg bg-[var(--background-elevated)] px-4 py-2"
            >
              <FileText size={18} className="text-[var(--accent-bright)]" />
              <span className="max-w-[220px] truncate text-sm">{file.name}</span>
              <button
                type="button"
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  setFile(null);
                  if (inputRef.current) inputRef.current.value = "";
                }}
                className="ml-1 text-[var(--muted)] hover:text-[var(--danger)]"
              >
                <X size={16} />
              </button>
            </motion.div>
          ) : (
            <motion.div
              key="empty"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="flex flex-col items-center gap-2"
            >
              <motion.div
                animate={{ y: [0, -6, 0] }}
                transition={{ duration: 2.2, repeat: Infinity, ease: "easeInOut" }}
              >
                <UploadCloud size={34} className="text-[var(--accent)]" />
              </motion.div>
              <p className="text-sm text-[var(--foreground)]">
                Arrastra el plano de la pieza o haz click para elegirlo
              </p>
              <p className="text-xs text-[var(--muted)]">PDF, PNG o JPG</p>
            </motion.div>
          )}
        </AnimatePresence>
      </label>

      <textarea
        value={instrucciones}
        onChange={(e) => setInstrucciones(e.target.value)}
        placeholder="Instrucciones para la pieza (opcional): material, tolerancia, cantidad..."
        rows={2}
        className="mt-4 w-full resize-none rounded-lg border border-[var(--border)] bg-[var(--background-elevated)] px-3 py-2 text-sm outline-none placeholder:text-[var(--muted)] focus:border-[var(--accent)]"
      />

      <motion.button
        type="button"
        disabled={!file || cargando}
        onClick={() => file && onSubmit(file, instrucciones)}
        whileHover={file && !cargando ? { scale: 1.02 } : undefined}
        whileTap={file && !cargando ? { scale: 0.98 } : undefined}
        className="mt-4 flex w-full items-center justify-center gap-2 rounded-lg bg-[var(--accent)] px-4 py-2.5 text-sm font-medium text-white transition-opacity disabled:cursor-not-allowed disabled:opacity-40"
      >
        {cargando ? (
          <>
            <Loader2 size={16} className="animate-spin" /> Analizando plano...
          </>
        ) : (
          <>
            Analizar plano <ArrowRight size={16} />
          </>
        )}
      </motion.button>
    </motion.div>
  );
}
