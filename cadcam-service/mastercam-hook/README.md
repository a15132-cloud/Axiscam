# Mastercam Hook Bridge

## Por que existe esto

SolidWorks expone un servidor COM al que cualquier proceso externo se conecta
(`Marshal.GetActiveObject` / `new SldWorks()`). **Mastercam no funciona asi.**
El SDK de automatizacion de Mastercam (NET-Hooks) se carga **dentro** del
proceso `Mastercam.exe` como un add-in (`.dll` registrada en `Mastercam.exe.config`
o via el Mastercam Add-In Manager). No hay forma soportada de "llamar a
Mastercam" desde un proceso .NET externo sin que Mastercam mismo cargue tu
codigo.

Por eso `Axiscam.CadCamService.Mastercam` (el proyecto hermano en `src/`) es un
cliente HTTP hacia un servidor local (`http://127.0.0.1:5271` por defecto) que
**este** hook expone desde dentro de `Mastercam.exe`. El hook recibe la
peticion HTTP, la traduce a llamadas reales del SDK de Mastercam, y devuelve
el resultado.

```
Axiscam.CadCamService.Api (proceso aparte)
        │  HTTP (Capa 4 externa, ver ARCHITECTURE.md)
        ▼
Axiscam.CadCamService.Mastercam (mismo proceso que el Api)
        │  HTTP loopback (localhost:5271)
        ▼
Mastercam.exe
  └── AxiscamMastercamHook.dll  (este directorio, add-in NET-Hook)
        │  SDK real de Mastercam (NET-Hooks)
        ▼
  Mastercam corriendo en background en el servidor Windows
```

## Que falta implementar

Este directorio es un **esqueleto**, no una implementacion terminada. El SDK
NET-Hooks de Mastercam se distribuye bajo NDA junto con la licencia de
desarrollador (pedirlo a CNC Software o al distribuidor local) y su superficie
de API exacta varia por version de Mastercam -- no se puede escribir con
certeza sin tener el SDK real instalado y la documentacion de esa version en
mano. Lo que si se puede dejar listo de antemano es el **contrato HTTP** que
`Axiscam.CadCamService.Mastercam/MastercamService.cs` ya espera:

| Metodo | Endpoint | Body | Debe hacer en el SDK real |
|---|---|---|---|
| Health | `GET /hook/health` | - | Confirmar que Mastercam esta listo (documento activo, no hay dialogo modal bloqueando) |
| Importar | `POST /hook/importar` | `{ archivoId }` | Abrir/importar el STEP exportado por SolidWorks en una nueva sesion de Mastercam |
| Trayectoria | `POST /hook/trayectoria` | `{ estrategia, herramienta, material }` | Crear la operacion de maquinado (Mill Toolpaths) con la estrategia/herramienta pedidas |
| Simular | `POST /hook/simular` | `{ sesionMastercamId }` | Correr el Backplot/Verify y devolver si hubo colisiones + tiempo de ciclo |
| Postprocesar | `POST /hook/postprocesar` | `{ sesionMastercamId, postprocesador }` | Correr el postprocesador (.pst) indicado y devolver el NC resultante |

## Pasos sugeridos para implementarlo (Fase 2, con el SDK real en mano)

1. Crear un proyecto de Class Library (net48 o la version que pida el SDK de
   Mastercam instalado -- muchas versiones de Mastercam siguen en .NET
   Framework, no .NET 8) referenciando los ensamblados del NET-Hooks SDK.
2. Implementar la interfaz de hook que Mastercam espera (tipicamente algo como
   `IMastercamAddIn` / registro via `Mastercam.exe.config`) para que Mastercam
   cargue la DLL al iniciar.
3. Dentro del hook, levantar un `HttpListener` o un mini servidor Kestrel
   embebido escuchando en `127.0.0.1:5271` (mismo puerto que
   `MastercamOptions.HookBridgeUrl`), y mapear los 5 endpoints de la tabla de
   arriba a las llamadas reales del SDK (creacion de toolpaths, backplot,
   postprocesado).
4. Arrancar Mastercam en el servidor Windows con el hook cargado (puede correr
   minimizado/en background, igual que SolidWorks -- sigue sin ser RPA, es el
   SDK oficial corriendo dentro del proceso oficial).

No se incluye codigo C# especulativo del hook en si porque las clases exactas
del namespace `Mastercam.*` dependen de la version del SDK licenciado -- mejor
no fabricar llamadas a una API que no se puede validar. El contrato HTTP de
arriba si es estable y es lo que el resto de Axiscam ya asume.
