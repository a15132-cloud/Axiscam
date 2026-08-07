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
    <div className="panel p-4 sm:p-5">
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
        className={`flex cursor-pointer flex-col items-center justify-center gap-2.5 rounded-[var(--radius-md)] border border-dashed px-6 py-9 text-center transition-colors ${
          dragOver ? "border-[var(--accent)] bg-[var(--accent-dim)]/30" : "border-[var(--border-strong)] hover:border-[var(--muted-2)]"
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
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.15 }}
              className="flex items-center gap-2 rounded-[var(--radius-sm)] border border-[var(--border)] bg-[var(--panel-hover)] px-3 py-1.5"
            >
              <FileText size={16} className="text-[var(--accent)]" />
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
                <X size={14} />
              </button>
            </motion.div>
          ) : (
            <motion.div
              key="empty"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.15 }}
              className="flex flex-col items-center gap-2"
            >
              <UploadCloud size={26} strokeWidth={1.5} className="text-[var(--muted)]" />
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
        className="mt-3 w-full resize-none rounded-[var(--radius-sm)] border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-sm outline-none placeholder:text-[var(--muted-2)] focus:border-[var(--accent)]"
      />

      <button
        type="button"
        disabled={!file || cargando}
        onClick={() => file && onSubmit(file, instrucciones)}
        className="mt-3 flex w-full items-center justify-center gap-2 rounded-[var(--radius-sm)] bg-[var(--accent)] px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-[var(--accent-hover)] disabled:cursor-not-allowed disabled:opacity-40"
      >
        {cargando ? (
          <>
            <Loader2 size={15} className="animate-spin-slow" /> Analizando plano...
          </>
        ) : (
          <>
            Analizar plano <ArrowRight size={15} />
          </>
        )}
      </button>
    </div>
  );
}
