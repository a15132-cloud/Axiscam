"use client";

import { motion } from "framer-motion";
import { AxiscamLogo } from "./AxiscamLogo";

interface MessageBubbleProps {
  from: "usuario" | "agente" | "sistema";
  children: React.ReactNode;
}

export function MessageBubble({ from, children }: MessageBubbleProps) {
  const esUsuario = from === "usuario";
  const esSistema = from === "sistema";

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, ease: "easeOut" }}
      className={`flex items-start gap-2.5 ${esUsuario ? "flex-row-reverse" : ""}`}
    >
      {!esUsuario && !esSistema && (
        <div className="mt-0.5 shrink-0">
          <AxiscamLogo size={26} animateOnMount={false} />
        </div>
      )}
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
          esUsuario
            ? "rounded-tr-sm bg-[var(--accent)] text-white"
            : esSistema
              ? "rounded-lg border border-dashed border-[var(--border)] bg-transparent text-[var(--muted)] text-xs italic"
              : "rounded-tl-sm border border-[var(--border)] bg-[var(--background-elevated)]"
        }`}
      >
        {children}
      </div>
    </motion.div>
  );
}
