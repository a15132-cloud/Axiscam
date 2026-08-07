# Roadmap

Construcción por fases, probando cada capa por separado antes de integrar — como se pidió.

## Fase 1 — Fundacional (este entregable)

- [x] Arquitectura y contratos entre servicios definidos.
- [x] Capa 3 (visión) funcional con la API de Claude — probable de forma aislada con `pytest`.
- [x] Capa 5 (base de conocimiento) con datos iniciales de materiales/herramientas/velocidades — a validar con el maquinista.
- [x] Capa 2 (orquestador) con loop de tool-use y máquina de estados de aprobación — probado en modo simulación.
- [x] Capa 4 contratos + implementación **Simulation** (sin dependencias de Windows) para poder correr el flujo completo de punta a punta ya mismo.
- [x] Capa 1 (frontend de chat) con las 3 tarjetas de aprobación y logo animado.
- [ ] Implementaciones reales `Axiscam.CadCamService.SolidWorks` / `Axiscam.CadCamService.Mastercam` (requieren el servidor Windows del taller — ver `WINDOWS_SETUP.md`). Se entrega el esqueleto con las llamadas COM/SDK correctas pero **sin poder probarlas** fuera de esa máquina.

## Fase 2 — Validación con el taller real

- [ ] Sesión con el maquinista para revisar y corregir `knowledge/data/*.yaml` (herramientas reales del taller, velocidades/avances que usan, postprocesador Haas exacto).
- [ ] Probar Capa 4 real contra el servidor Windows: crear boceto → extruir → exportar STEP → importar a Mastercam → generar trayectoria → simular → postear G-code, con piezas reales del taller.
- [ ] Ajustar prompts de Capa 3 con planos reales del taller (su formato de cajetín, sus convenciones de cotas).

## Fase 3 — Multi-tenant / producto vendible

- [ ] Soporte multi-postprocesador más allá de Haas (Fanuc, Siemens, otros) — ya está en el diseño de `cadcam-service` como configuración, falta poblar más posts.
- [ ] Aislamiento por cliente/taller (cada uno con su propio servidor Windows + su propia base de conocimiento).
- [ ] Auditoría/trazabilidad completa: quién aprobó qué, cuándo, con qué JSON/modelo/G-code exacto (crítico para responsabilidad legal si una pieza sale mal).
- [ ] Manejo de features más allá de piezas prismáticas simples (superficies complejas, multi-eje) si el mercado objetivo lo pide.

## Fuera de alcance por ahora (explícitamente, por instrucción del proyecto)

- Machine learning para decisiones de maquinado — Capa 5 es reglas explícitas.
- RPA / control remoto de pantalla — todo es API/SDK directo.
- Saltarse la aprobación humana antes de mandar G-code a máquina — nunca.
