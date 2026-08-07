"use client";

import { AxiscamLogo } from "@/components/AxiscamLogo";
import { ChatShell } from "@/components/ChatShell";

export default function Home() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="border-b border-[var(--border)] px-4 py-3 sm:px-6">
        <div className="mx-auto flex w-full max-w-2xl items-center gap-3">
          <AxiscamLogo size={26} />
          <span className="text-[15px] font-semibold tracking-tight">Axiscam</span>
          <span className="rounded border border-[var(--border)] px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wider text-[var(--muted)]">
            Fase 1 &middot; Simulacion
          </span>
          <span className="ml-auto hidden text-xs text-[var(--muted-2)] sm:block">
            Diseno &rarr; Manufactura &rarr; Codigo G
          </span>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col gap-4 px-4 py-8 sm:px-6">
        <div>
          <h1 className="text-lg font-semibold tracking-tight text-[var(--foreground)]">
            Sube un plano para empezar
          </h1>
          <p className="mt-1 text-sm text-[var(--muted)]">
            El agente extrae medidas y tolerancias, modela en SolidWorks y genera trayectorias en
            Mastercam. Tu revisas y apruebas en cada paso critico.
          </p>
        </div>

        <ChatShell />
      </main>

      <footer className="border-t border-[var(--border)] px-4 py-3 text-center text-[11px] text-[var(--muted-2)] sm:px-6">
        Modo simulacion &mdash; sin SolidWorks/Mastercam reales conectados. Ver docs/ROADMAP.md
      </footer>
    </div>
  );
}
