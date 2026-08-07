"use client";

import { motion } from "framer-motion";

interface MessageBubbleProps {
  from: "usuario" | "agente" | "sistema";
  children: React.ReactNode;
}

export function MessageBubble({ from, children }: MessageBubbleProps) {
  const esUsuario = from === "usuario";
  const esSistema = from === "sistema";

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25, ease: "easeOut" }}
      className={`flex ${esUsuario ? "justify-end" : "justify-start"}`}
    >
      <div
        className={`max-w-[85%] rounded-[var(--radius-md)] px-3.5 py-2 text-sm leading-relaxed ${
          esUsuario
            ? "bg-[var(--accent)] text-white"
            : esSistema
              ? "border border-dashed border-[var(--border-strong)] bg-transparent text-xs italic text-[var(--muted)]"
              : "border border-[var(--border)] bg-[var(--panel)]"
        }`}
      >
        {children}
      </div>
    </motion.div>
  );
}
