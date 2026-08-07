# Axiscam

**Agente de IA que automatiza el flujo completo Diseño (SolidWorks) → Manufactura (Mastercam) → Código G**, con un humano revisando y aprobando en los puntos críticos.

Un usuario sube un plano (PDF, imagen, DXF/DWG) en un chat. El agente extrae las medidas y tolerancias, genera el modelo 3D en SolidWorks, pasa el modelo a Mastercam, genera las trayectorias de corte, simula el maquinado y exporta el código G — todo vía las APIs oficiales de ambos programas, sin abrir ninguna interfaz gráfica y sin RPA/control remoto de pantalla.

> Estado: **Fase 1 — scaffolding + Capas 1-3 funcionales en modo simulación.** Las Capas 4 (SolidWorks/Mastercam reales) requieren desplegar `cadcam-service` en un servidor Windows con ambos programas licenciados. Ver [docs/ROADMAP.md](docs/ROADMAP.md).

## Arquitectura

```
┌─────────────────────┐      ┌──────────────────────────┐      ┌───────────────────────────┐
│  frontend (Next.js)  │◄────►│  orchestrator (Python)    │◄────►│  cadcam-service (.NET)      │
│  Capa 1 — Chat UI     │ WS/  │  Capa 2 — Agente (Claude)  │ REST │  Capa 4 — SolidWorks API      │
│                       │ REST │  Capa 3 — Visión (Claude)  │      │           Mastercam SDK       │
│                       │      │  Capa 5 — Base de conoc.   │      │  (corre en Windows con        │
│                       │      │  Capa 6 — Gates de aprob.  │      │   SW + MC instalados/activos) │
└─────────────────────┘      └──────────────────────────┘      └───────────────────────────┘
```

Ver el detalle completo de cada capa, decisiones de diseño y contratos entre servicios en [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Estructura del repo

| Carpeta | Qué es | Lenguaje |
|---|---|---|
| `frontend/` | Chat web: subir plano, confirmar datos extraídos, aprobar modelo/código G | Next.js + React + TypeScript |
| `orchestrator/` | Cerebro del agente: loop de tool-use con Claude, extracción de visión, base de conocimiento de maquinado, máquina de estados de aprobación | Python (FastAPI) |
| `cadcam-service/` | Wrapper de las APIs de SolidWorks (COM) y Mastercam (NET-Hooks). Expone un REST API interno que el orquestador consume. Incluye una implementación **Simulation** sin dependencias de Windows para desarrollar/demostrar sin licencias. | C# / .NET 8 |
| `docs/` | Arquitectura, guía de despliegue en Windows, roadmap | Markdown |

## Arranque rápido (modo simulación, sin SolidWorks/Mastercam)

```bash
# 1. Orquestador
cd orchestrator
cp .env.example .env   # agrega tu ANTHROPIC_API_KEY
pip install -e ".[dev]"
uvicorn axiscam_orchestrator.main:app --reload --port 8000

# 2. Frontend
cd frontend
npm install
npm run dev   # http://localhost:3000
```

En modo simulación, `orchestrator` habla con un `cadcam-service` de mentiras (in-process, ver `orchestrator/src/axiscam_orchestrator/clients/cadcam_client.py`) que genera respuestas realistas (STEP falso, G-code de ejemplo, etc.) para poder probar el flujo de chat, extracción de plano y aprobaciones humanas de principio a fin sin tocar Windows.

Cuando el servidor Windows con SolidWorks + Mastercam esté listo, se despliega `cadcam-service/` ahí (ver [docs/WINDOWS_SETUP.md](docs/WINDOWS_SETUP.md)) y se apunta `CADCAM_SERVICE_URL` del orquestador a esa máquina — el resto del sistema no cambia.

## Licencia / uso

Proyecto privado — todos los derechos reservados.
