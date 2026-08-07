# Desplegar el frontend en Vercel

Este repo es un **monorepo**: `frontend/` no esta en la raiz, esta un nivel adentro junto con `orchestrator/` y `cadcam-service/`. Si Vercel no deja abrir/desplegar el proyecto, la causa casi siempre es esa: Vercel por defecto busca un `package.json` en la raiz del repo y no lo encuentra (`Axiscam/package.json` no existe, existe `Axiscam/frontend/package.json`).

## Fix ya aplicado en el repo

Se agrego un `vercel.json` en la raiz que le dice a Vercel donde esta el proyecto real:

```json
{
  "buildCommand": "cd frontend && npm install && npm run build",
  "installCommand": "echo skip-root-install",
  "outputDirectory": "frontend/.next",
  "framework": "nextjs"
}
```

Con esto, al importar el repo en Vercel **tal cual, sin tocar nada mas**, deberia detectar y buildear `frontend/` correctamente.

Si prefieres la config por dashboard en vez del `vercel.json` (tambien funciona y es mas explicito): en el proyecto de Vercel &rarr; **Settings &rarr; General &rarr; Root Directory** &rarr; poner `frontend`.

## Variable de entorno obligatoria

El frontend necesita saber donde esta el orquestador (Capa 2). En Vercel &rarr; **Settings &rarr; Environment Variables**:

```
NEXT_PUBLIC_API_URL = https://<tu-orchestrator-publico>
```

**Importante:** el `orchestrator/` (FastAPI/Python) no esta desplegado en ningun lado todavia -- hoy solo corre en `localhost`. Si despliegas el frontend en Vercel sin desplegar tambien el orquestador en un servidor publico, la pagina va a cargar pero el chat va a fallar al intentar subir un plano (no va a poder llegar a `http://localhost:8000` desde el navegador del usuario ni desde los servidores de Vercel).

Opciones razonables para desplegar `orchestrator/` (elige una, no hace falta usar Vercel para esto):
- **Railway / Render / Fly.io** -- soportan apps Python/FastAPI directo desde este mismo repo (root directory = `orchestrator/`), con un plan gratuito/barato suficiente para desarrollo.
- Un servidor propio (VPS) corriendo `uvicorn axiscam_orchestrator.main:app`.

Una vez que `orchestrator` tenga una URL publica, se pone esa URL en `NEXT_PUBLIC_API_URL` en Vercel y se vuelve a desplegar (o "Redeploy" desde el dashboard).

## Si el build sigue sin funcionar

Manda el mensaje de error exacto que te muestra Vercel (el log del build, no solo "no me deja abrirlo") -- con eso se puede diagnosticar el problema real en vez de adivinar.
