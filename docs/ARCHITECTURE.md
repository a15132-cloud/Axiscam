# Arquitectura de Axiscam

## Principio rector

El agente **nunca** actúa a ciegas. Cada transición entre capas que involucra una decisión irreversible o costosa (modelar con medidas mal leídas, mecanizar con la trayectoria equivocada, mandar G-code incorrecto a una máquina física) pasa por un **gate de aprobación humana explícito** (Capa 6). El LLM decide *qué* herramienta llamar y *cuándo*, pero no decide saltarse una aprobación.

## Capas

### Capa 1 — Frontend de chat (`frontend/`)

Next.js + React. Responsabilidades:
- Subir archivo del plano (PDF/imagen/DXF) + instrucciones en lenguaje natural.
- Renderizar la conversación con el agente, incluyendo tarjetas especiales para cada gate de aprobación (Capa 6): confirmación de JSON de pieza, preview del modelo 3D, preview de simulación de maquinado + G-code.
- No contiene lógica de negocio — es una vista sobre el estado que expone el orquestador vía REST + WebSocket.

### Capa 2 — Agente orquestador (`orchestrator/`, Python)

Loop de tool-use con la API de Anthropic (Claude). Ver `orchestrator/src/axiscam_orchestrator/agent/orchestrator.py`.

- Recibe el mensaje del usuario + archivo adjunto.
- Le da a Claude la lista de tools (Capa 4, definidas en `agent/tools.py`) más "meta-tools" internas (`solicitar_aprobacion_humana`, `consultar_base_conocimiento`).
- Ejecuta las tool calls que Claude decide, en orden, manejando reintentos con backoff exponencial ante fallos transitorios del `cadcam-service`.
- Aplica la máquina de estados de `agent/state.py`, que **bloquea** físicamente la ejecución de las tools de las Capas 3 checkpoints — el LLM puede "querer" llamar `exportar_codigo_g_mastercam` pero la tool no se ejecuta si el estado de la sesión no tiene los 3 gates de la Capa 6 aprobados en orden. Esto es una salvaguarda a nivel de código, no solo de prompt.

### Capa 3 — Visión / extracción de datos del plano (`orchestrator/src/axiscam_orchestrator/vision/`)

- `extractor.py` manda la imagen/PDF a Claude (que soporta ambos formatos nativamente) con un prompt estructurado y **structured output vía tool-use forzado** (no texto libre) para obtener el JSON de la pieza.
- `schemas.py` define el contrato con Pydantic (ver ejemplo en la especificación original del proyecto): dimensiones, features (barrenos, chaflanes, roscas, bolsillos...), tolerancias, material, cajetín.
- El resultado **siempre** se muestra al usuario antes de continuar (primer gate de Capa 6).
- No se promete 100% de precisión — el prompt pide a Claude marcar campos de baja confianza (`confianza: "baja"`) para que el frontend los resalte y el humano los revise con más cuidado.

### Capa 4 — Herramientas / servicio CAD-CAM (`cadcam-service/`, C#/.NET 8)

Las 8 tools de la especificación original, expuestas como endpoints REST que el orquestador Python consume vía `clients/cadcam_client.py`:

| Tool | Endpoint |
|---|---|
| `crear_boceto_solidworks` | `POST /solidworks/sketches` |
| `extruir_solidworks` | `POST /solidworks/features/extrude` |
| `agregar_feature_solidworks` | `POST /solidworks/features` |
| `exportar_modelo_solidworks` | `POST /solidworks/export` |
| `importar_a_mastercam` | `POST /mastercam/import` |
| `generar_trayectoria_mastercam` | `POST /mastercam/toolpaths` |
| `simular_maquinado_mastercam` | `POST /mastercam/simulate` |
| `exportar_codigo_g_mastercam` | `POST /mastercam/post` |

Cada endpoint delega a una implementación de `ISolidWorksService` / `IMastercamService` (definidas en `Axiscam.CadCamService.Core`). Hay **dos** implementaciones:

1. **`Axiscam.CadCamService.SolidWorks` / `Axiscam.CadCamService.Mastercam`** — las implementaciones reales. Usan interop COM temprano (`SOLIDWORKS.Interop.sldworks`, `SOLIDWORKS.Interop.swconst`) y el SDK NET-Hooks de Mastercam. **Solo compilan y corren en Windows con SolidWorks/Mastercam instalados** (las DLLs de interop se generan a partir de la instalación local — no son paquetes NuGet públicos). Documentado en detalle en [WINDOWS_SETUP.md](WINDOWS_SETUP.md).
2. **`Axiscam.CadCamService.Simulation`** — implementación 100% gestionada, sin dependencias de Windows/COM, que genera resultados sintéticos pero realistas (STEP de placeholder, tiempos de ciclo estimados por heurística, G-code de ejemplo con el postprocesador elegido). Permite correr **todo** el stack (frontend + orchestrator + cadcam-service) en Linux/Mac para desarrollo, demos y pruebas automatizadas, y sirve de contrato de referencia para las implementaciones reales.

La selección de implementación es un flag de configuración (`CADCAM_MODE=simulation|solidworks_mastercam`), nunca un cambio de código en el orquestador.

**No se usa RPA** en ningún punto — ni Selenium, ni control de mouse/teclado, ni TeamViewer. Toda comunicación con SolidWorks/Mastercam es vía sus SDKs oficiales.

### Capa 5 — Base de conocimiento de manufactura (`orchestrator/src/axiscam_orchestrator/knowledge/`)

- Reglas explícitas en YAML (`knowledge/data/*.yaml`): materiales, herramientas de corte disponibles, velocidades/avances recomendados por combinación material+herramienta+operación.
- `rules.py` es un motor de reglas simple (lookup + interpolación), **no ML**. Cuando el maquinista del taller valide/corrija estos datos, se actualizan los YAML — no hace falta reentrenar nada.
- El orquestador consulta esta capa antes de llamar `generar_trayectoria_mastercam` para decidir estrategia/herramienta/velocidades, y muestra su razonamiento al usuario.

### Capa 6 — Verificación humana (`orchestrator/src/axiscam_orchestrator/agent/state.py` + tarjetas en el frontend)

Tres gates obligatorios, modelados como estados en la máquina de estados de la sesión:

1. `PENDIENTE_CONFIRMACION_PLANO` → tras Capa 3, antes de tocar SolidWorks.
2. `PENDIENTE_CONFIRMACION_MODELO` → tras generar el modelo 3D, antes de pasar a Mastercam.
3. `PENDIENTE_CONFIRMACION_GCODE` → tras simular el maquinado, antes de exportar el G-code final.

Cada gate solo avanza cuando el frontend manda una aprobación explícita del usuario (`POST /jobs/{id}/approve`). Un rechazo regresa el flujo al paso anterior con el feedback del usuario incorporado al contexto del agente.

## Por qué esta separación de servicios

SolidWorks y Mastercam **solo** exponen sus SDKs de automatización (COM API y NET-Hooks/C-Hooks respectivamente) en Windows, y requieren que el programa/licencia esté activo en esa máquina. Python no tiene bindings maduros para ninguno de los dos. Por eso la Capa 4 vive en un servicio .NET separado que corre en el servidor Windows del taller, y habla con el orquestador (que sí puede vivir en Linux, en la nube, donde sea) vía REST interno. Esto también aísla el "blast radius": un crash de SolidWorks no tumba el chat ni el agente, solo ese servicio, que el orquestador reintenta con backoff.
