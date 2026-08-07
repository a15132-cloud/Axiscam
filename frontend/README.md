# Axiscam &mdash; frontend

Chat de la Capa 1 (ver `../docs/ARCHITECTURE.md`). Next.js 16 (App Router) + TypeScript + Tailwind v4 + Framer Motion.

## Arranque

```bash
npm install
cp .env.local.example .env.local   # apunta a orchestrator (Capa 2), default http://localhost:8000
npm run dev
```

Requiere que `orchestrator` este corriendo (ver `../orchestrator/README` / `../README.md`). En modo `CADCAM_MODE=simulation` (default) no hace falta nada de Windows/SolidWorks/Mastercam para ver el flujo completo funcionando.

## Estructura

- `src/components/AxiscamLogo.tsx` &mdash; isotipo animado (SVG + Framer Motion).
- `src/components/ChatShell.tsx` &mdash; orquesta el estado del job y renderiza el feed de chat.
- `src/components/PiezaConfirmCard.tsx`, `ModelPreviewCard.tsx`, `GcodePreviewCard.tsx` &mdash; las 3 tarjetas de aprobacion humana (Capa 6, gates 1-3).
- `src/components/StatusTimeline.tsx` &mdash; pipeline visual de las 7 etapas del job.
- `src/lib/api.ts` / `src/lib/types.ts` &mdash; cliente REST hacia `orchestrator` y tipos espejo de sus schemas Pydantic.

## Notas

- Next.js 16 valida el header `Origin` en el dev server: acceder por `http://localhost:3000` (no `127.0.0.1:3000`) durante desarrollo local para evitar 403 en los assets.
