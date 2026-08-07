"use client";

import { motion } from "framer-motion";
import { AxiscamLogo } from "@/components/AxiscamLogo";
import { ChatShell } from "@/components/ChatShell";

export default function Home() {
  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-8 px-4 py-10 sm:px-6">
      <motion.header
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="flex flex-col items-center gap-3 text-center"
      >
        <AxiscamLogo size={72} />
        <div>
          <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">
            <span className="gradient-text">Axiscam</span>
          </h1>
          <p className="mt-1 text-sm text-[var(--muted)]">
            Del plano al codigo G, automatizado. SolidWorks + Mastercam, con revision humana en cada paso critico.
          </p>
        </div>
      </motion.header>

      <ChatShell />

      <footer className="pb-4 text-center text-[10px] text-[var(--muted)]">
        Fase 1 &middot; modo simulacion (sin SolidWorks/Mastercam reales) &mdash; ver docs/ROADMAP.md
      </footer>
    </main>
  );
}
