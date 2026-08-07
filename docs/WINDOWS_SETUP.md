# Despliegue de `cadcam-service` en el servidor Windows

Esta guía es para cuando se conecten las implementaciones **reales** de SolidWorks/Mastercam (hoy el repo trae `Axiscam.CadCamService.Simulation`, que no necesita nada de esto).

## Requisitos del servidor

- Windows Server 2019+ o Windows 10/11 Pro (licencia de servidor recomendada para producción).
- SolidWorks (versión que use el taller) **instalado y con licencia activa** — la licencia de red o standalone debe poder tomarse sin que un usuario haya iniciado sesión interactiva de escritorio si el servicio corre como Windows Service; si no, correrlo como app de consola bajo una sesión de usuario con auto-login.
- Mastercam (versión que use el taller) **instalado y con licencia activa**, incluyendo el SDK NET-Hooks (`Mastercam SDK` se instala aparte del producto — pedirlo a CNC Software o al distribuidor local).
- .NET 8 SDK + ASP.NET Core Runtime.
- Puerto interno (por defecto `5270`) accesible desde donde corra `orchestrator` (VPN/red privada — **no** exponer este servicio a internet directamente).

## Paso 1 — Generar los interop assemblies de SolidWorks

SolidWorks no publica sus interop DLLs en NuGet. Se generan localmente desde la instalación:

```powershell
# Típicamente en:
# C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\*.tlb
# Usar tlbimp o referenciar directo los .tlb desde el .csproj con <COMReference>
```

`Axiscam.CadCamService.SolidWorks.csproj` ya trae las referencias `<COMReference>` apuntando a los nombres estándar (`SldWorks.tlb`, `swconst.tlb`, `swcommands.tlb`). Ajustar la ruta si la instalación no es la default.

## Paso 2 — Referenciar el SDK de Mastercam

Copiar los ensamblados del NET-Hooks SDK (provistos por CNC Software junto con la licencia de desarrollador) a `cadcam-service/lib/mastercam/` y actualizar `Axiscam.CadCamService.Mastercam.csproj` si la versión/ruta cambia. Ese SDK trae su propio NDA — no se puede commitear al repo.

## Paso 3 — Configurar el modo real

```powershell
setx CADCAM_MODE solidworks_mastercam
setx SOLIDWORKS_MODEL_PATH "C:\Axiscam\models"
setx MASTERCAM_POST_LIBRARY_PATH "C:\Axiscam\posts"
```

## Paso 4 — Correr como Windows Service

```powershell
cd cadcam-service
dotnet publish src/Axiscam.CadCamService.Api -c Release -o C:\Axiscam\cadcam-service
sc.exe create AxiscamCadCamService binPath= "C:\Axiscam\cadcam-service\Axiscam.CadCamService.Api.exe"
sc.exe start AxiscamCadCamService
```

> Si SolidWorks/Mastercam requieren sesión de escritorio interactiva para tomar la licencia (común en algunas configuraciones), en vez de Windows Service usar Programador de tareas con "Ejecutar solo si el usuario inició sesión" + auto-login del server, o una sesión RDP persistente. Esto **no** es RPA — el proceso sigue hablando con las APIs COM/SDK directamente, solo necesita que el proceso host (SolidWorks/Mastercam) tenga una sesión de Windows donde vivir.

## Paso 5 — Apuntar el orquestador

En `orchestrator/.env`:

```
CADCAM_SERVICE_URL=https://<ip-o-hostname-del-server-windows>:5270
```

## Validación

`GET /health` en el servicio debe reportar `solidworks: "connected"` y `mastercam: "connected"` (hace un ping real vía COM/SDK, no solo "el proceso está arriba"). Si falla, revisar que SolidWorks/Mastercam puedan abrirse manualmente una vez en esa sesión de Windows para aceptar EULAs/activar licencia — después de eso el servicio los controla en background sin mostrar UI.
