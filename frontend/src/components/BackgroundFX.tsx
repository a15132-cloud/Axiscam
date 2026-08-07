"use client";

import { motion } from "framer-motion";

/** Fondo animado: grid tipo plano tecnico + un par de orbes de luz difusa. Puramente decorativo. */
export function BackgroundFX() {
  return (
    <div className="fixed inset-0 -z-10 overflow-hidden bg-[var(--background)]">
      <div className="bg-grid absolute inset-0 opacity-60" aria-hidden />
      <motion.div
        className="glow-orb absolute -top-40 -left-24 h-96 w-96 rounded-full bg-[var(--accent-soft)]"
        aria-hidden
      />
      <motion.div
        className="glow-orb absolute top-1/3 -right-32 h-[28rem] w-[28rem] rounded-full bg-[var(--accent)]"
        style={{ animationDelay: "2s" }}
        aria-hidden
      />
      <motion.div
        className="glow-orb absolute bottom-0 left-1/3 h-72 w-72 rounded-full bg-[var(--accent-bright)]"
        style={{ animationDelay: "4s" }}
        aria-hidden
      />
      <div className="absolute inset-0 bg-gradient-to-b from-transparent via-transparent to-[var(--background)]" />
    </div>
  );
}
