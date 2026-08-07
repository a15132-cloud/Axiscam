using System.Runtime.InteropServices;
using Axiscam.CadCamService.Core.Interfaces;
using Axiscam.CadCamService.Core.Models;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Options;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

namespace Axiscam.CadCamService.SolidWorks;

public sealed class SolidWorksOptions
{
    /// <summary>Ruta a la plantilla de parte (.prtdot) usada para piezas nuevas.</summary>
    public string PlantillaParteDefault { get; set; } = @"C:\Axiscam\templates\parte_mm.prtdot";

    /// <summary>Carpeta donde se guardan los modelos exportados para Mastercam.</summary>
    public string CarpetaModelos { get; set; } = @"C:\Axiscam\models";
}

/// <summary>
/// Implementacion REAL de <see cref="ISolidWorksService"/> via COM interop
/// (early-bound, SolidWorks.Interop.sldworks). Corre SolidWorks en background
/// (Visible = false) -- nunca abre la interfaz grafica para el usuario.
///
/// IMPORTANTE: los nombres de metodos/overloads de la API de SolidWorks varian
/// ligeramente entre versiones (ej. FeatureExtrusion2 vs FeatureExtrusion3,
/// InsertHoleFeature vs el Hole Wizard "moderno"). El codigo de abajo esta
/// escrito contra la superficie de API tipica documentada por SolidWorks para
/// automatizacion basica de boceto/extrusion/features -- VALIDAR y ajustar
/// contra la version real instalada en el servidor antes de confiar en el en
/// produccion (ver docs/WINDOWS_SETUP.md y docs/ROADMAP.md Fase 2).
/// </summary>
public sealed class SolidWorksService : ISolidWorksService, IDisposable
{
    private readonly ILogger<SolidWorksService> _logger;
    private readonly SolidWorksOptions _options;
    private ISldWorks? _swApp;
    private readonly object _lock = new();

    public SolidWorksService(ILogger<SolidWorksService> logger, IOptions<SolidWorksOptions> options)
    {
        _logger = logger;
        _options = options.Value;
    }

    private ISldWorks App
    {
        get
        {
            lock (_lock)
            {
                if (_swApp is not null)
                {
                    return _swApp;
                }

                try
                {
                    // Reutiliza una instancia de SolidWorks ya corriendo en background, si existe.
                    _swApp = (ISldWorks)Marshal.GetActiveObject("SldWorks.Application");
                }
                catch (COMException)
                {
                    var swType = Type.GetTypeFromProgID("SldWorks.Application")
                        ?? throw new InvalidOperationException(
                            "SolidWorks no esta instalado o registrado (ProgID 'SldWorks.Application' no encontrado).");
                    _swApp = (ISldWorks)Activator.CreateInstance(swType)!;
                }

                _swApp.Visible = false;
                _swApp.UserControl = false;
                _logger.LogInformation("Conectado a SolidWorks en background.");
                return _swApp;
            }
        }
    }

    public Task<bool> EstaConectadoAsync(CancellationToken ct = default)
    {
        try
        {
            _ = App.RevisionNumber;
            return Task.FromResult(true);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "SolidWorks no responde.");
            return Task.FromResult(false);
        }
    }

    public Task<BocetoResult> CrearBocetoAsync(CrearBocetoRequest request, CancellationToken ct = default)
    {
        var swModel = ObtenerOAbrirParteActiva();
        var skMgr = swModel.SketchManager;

        SeleccionarPlano(swModel, request.PlanoReferencia);
        skMgr.InsertSketch(true);

        foreach (var entidad in request.Geometria)
        {
            DibujarEntidad(skMgr, entidad);
        }

        skMgr.InsertSketch(true); // sale del modo de edicion de boceto
        var sketchFeature = (IFeature)swModel.SketchManager.ActiveSketch ?? UltimoFeature(swModel);
        var nombreBoceto = sketchFeature?.Name ?? $"Sketch_{Guid.NewGuid():N}";

        _logger.LogInformation("Boceto '{Nombre}' creado en plano {Plano}", nombreBoceto, request.PlanoReferencia);
        return Task.FromResult(new BocetoResult(nombreBoceto, request.PlanoReferencia, request.Geometria.Count));
    }

    public Task<ExtruirResult> ExtruirAsync(ExtruirRequest request, CancellationToken ct = default)
    {
        var swModel = ObtenerOAbrirParteActiva();
        swModel.ClearSelection2(true);
        swModel.Extension.SelectByID2(request.BocetoId, "SKETCH", 0, 0, 0, false, 0, null, 0);

        var featMgr = (IFeatureManager)swModel.FeatureManager;
        var distanciaMetros = request.DistanciaMm / 1000.0; // SolidWorks trabaja internamente en metros
        var esCorte = request.Operacion == "remover_material";

        IFeature feature = esCorte
            ? featMgr.FeatureCut4(
                Sd: true, Flip: false, Dir: false,
                T1: (int)swEndConditions_e.swEndCondBlind, T2: (int)swEndConditions_e.swEndCondBlind,
                D1: distanciaMetros, D2: 0,
                Dchk1: false, Dchk2: false, Ddir1: false, Ddir2: false,
                DAng1: 0, DAng2: 0, OffsetReverse1: false, OffsetReverse2: false,
                TranslateSurface1: false, TranslateSurface2: false, NormalCut: false,
                UseFeatScope: false, UseAutoSelect: true, AssemblyFeatureScope: false,
                AutoSelectComponents: true, PropagateFeatureToParts: false)
            : featMgr.FeatureExtrusion3(
                Sd: true, Flip: false, Dir: false,
                T1: (int)swEndConditions_e.swEndCondBlind, T2: (int)swEndConditions_e.swEndCondBlind,
                D1: distanciaMetros, D2: 0,
                Dchk1: false, Dchk2: false, Ddir1: false, Ddir2: false,
                DAng1: 0, DAng2: 0, OffsetReverse1: false, OffsetReverse2: false,
                TranslateSurface1: false, TranslateSurface2: false, Merge: true,
                UseFeatScope: false, UseAutoSelect: true, T0: (int)swStartConditions_e.swStartSketchPlane,
                StartOffset: 0, FlipStartOffset: false);

        var featureId = feature.Name;
        _logger.LogInformation("Feature '{Id}' ({Operacion}) creado desde boceto {Boceto}", featureId, request.Operacion, request.BocetoId);
        return Task.FromResult(new ExtruirResult(featureId, request.BocetoId, request.DistanciaMm, request.Operacion));
    }

    public Task<FeatureResult> AgregarFeatureAsync(AgregarFeatureRequest request, CancellationToken ct = default)
    {
        var swModel = ObtenerOAbrirParteActiva();
        var featMgr = (IFeatureManager)swModel.FeatureManager;

        IFeature? feature = request.Tipo switch
        {
            "chaflan" => AgregarChaflan(swModel, featMgr, request.Parametros),
            "redondeo" => AgregarRedondeo(swModel, featMgr, request.Parametros),
            "barreno" => AgregarBarreno(swModel, featMgr, request.Parametros),
            "rosca" => throw new NotSupportedException(
                "Feature 'rosca' requiere Hole Wizard con datos de rosca (norma/paso) -- " +
                "pendiente de implementar contra el Hole Wizard real (Fase 2, ver docs/ROADMAP.md)."),
            _ => throw new ArgumentOutOfRangeException(nameof(request), $"Tipo de feature no soportado: {request.Tipo}"),
        };

        var featureId = feature?.Name ?? $"feat_{Guid.NewGuid():N}";
        _logger.LogInformation("Feature '{Id}' tipo={Tipo} agregado", featureId, request.Tipo);
        return Task.FromResult(new FeatureResult(featureId, request.Tipo));
    }

    public Task<ExportarModeloResult> ExportarModeloAsync(ExportarModeloRequest request, CancellationToken ct = default)
    {
        var swModel = ObtenerOAbrirParteActiva();
        Directory.CreateDirectory(_options.CarpetaModelos);

        var extension = request.Formato.ToUpperInvariant() switch
        {
            "STEP" => "step",
            "IGES" => "igs",
            "PARASOLID" => "x_t",
            _ => throw new ArgumentOutOfRangeException(nameof(request), $"Formato no soportado: {request.Formato}"),
        };

        var archivoId = $"model_{Guid.NewGuid():N}"[..16];
        var rutaCompleta = Path.Combine(_options.CarpetaModelos, $"{archivoId}.{extension}");

        int errores = 0, advertencias = 0;
        var ok = swModel.Extension.SaveAs3(
            rutaCompleta,
            (int)swSaveAsVersion_e.swSaveAsCurrentVersion,
            (int)swSaveAsOptions_e.swSaveAsOptions_Silent,
            null, null, ref errores, ref advertencias);

        if (!ok || errores != 0)
        {
            throw new InvalidOperationException(
                $"SaveAs3 fallo exportando a {request.Formato} (errores={errores}, advertencias={advertencias}).");
        }

        _logger.LogInformation("Modelo exportado a {Ruta}", rutaCompleta);
        return Task.FromResult(new ExportarModeloResult(
            ArchivoId: archivoId,
            Formato: request.Formato,
            UrlDescarga: rutaCompleta,
            UrlPreview3d: null)); // TODO Fase 2: generar preview (ej. captura o glTF) para el frontend.
    }

    // ---- Helpers privados ----

    private IModelDoc2 ObtenerOAbrirParteActiva()
    {
        var activo = App.ActiveDoc as IModelDoc2;
        if (activo is not null)
        {
            return activo;
        }

        var nuevo = (IModelDoc2)App.NewDocument(_options.PlantillaParteDefault, 0, 0, 0);
        if (nuevo is null)
        {
            throw new InvalidOperationException(
                $"No se pudo crear una parte nueva desde la plantilla '{_options.PlantillaParteDefault}'.");
        }
        return nuevo;
    }

    private static void SeleccionarPlano(IModelDoc2 swModel, string planoReferencia)
    {
        var nombrePlano = planoReferencia switch
        {
            "XY" => "Top Plane",
            "XZ" => "Front Plane",
            "YZ" => "Right Plane",
            _ => throw new ArgumentOutOfRangeException(nameof(planoReferencia), $"Plano no reconocido: {planoReferencia}"),
        };
        swModel.Extension.SelectByID2(nombrePlano, "PLANE", 0, 0, 0, false, 0, null, 0);
    }

    private static void DibujarEntidad(ISketchManager skMgr, EntidadBoceto entidad)
    {
        double MM(string clave) => Convert.ToDouble(entidad.Parametros[clave]) / 1000.0; // mm -> m

        switch (entidad.Tipo)
        {
            case "rectangulo":
                skMgr.CreateCenterRectangle(
                    MM("centro_x_mm"), MM("centro_y_mm"), 0,
                    MM("centro_x_mm") + MM("ancho_mm") / 2, MM("centro_y_mm") + MM("alto_mm") / 2, 0);
                break;
            case "circulo":
                skMgr.CreateCircleByRadius(MM("centro_x_mm"), MM("centro_y_mm"), 0, MM("radio_mm"));
                break;
            case "linea":
                skMgr.CreateLine(MM("x1_mm"), MM("y1_mm"), 0, MM("x2_mm"), MM("y2_mm"), 0);
                break;
            case "arco":
                skMgr.CreateArc(
                    MM("centro_x_mm"), MM("centro_y_mm"), 0,
                    MM("x1_mm"), MM("y1_mm"), 0, MM("x2_mm"), MM("y2_mm"), 0, 1);
                break;
            default:
                throw new ArgumentOutOfRangeException(nameof(entidad), $"Entidad de boceto no soportada: {entidad.Tipo}");
        }
    }

    private static IFeature AgregarChaflan(IModelDoc2 swModel, IFeatureManager featMgr, Dictionary<string, object> p)
    {
        var distanciaM = Convert.ToDouble(p.GetValueOrDefault("distancia_mm", 1.0)) / 1000.0;
        // InsertFeatureChamfer requiere una seleccion previa de aristas/caras (Extension.SelectByID2) --
        // se asume que el llamador ya selecciono la arista objetivo antes de invocar esta tool.
        return (IFeature)featMgr.InsertFeatureChamfer(
            (int)swChamferType_e.swChamferAngleDistance, distanciaM, 45.0 * Math.PI / 180.0, 0, 0, 0, 0);
    }

    private static IFeature AgregarRedondeo(IModelDoc2 swModel, IFeatureManager featMgr, Dictionary<string, object> p)
    {
        var radioM = Convert.ToDouble(p.GetValueOrDefault("radio_mm", 1.0)) / 1000.0;
        return (IFeature)featMgr.FeatureFillet3(
            (int)swFilletType_e.swFilletConstant, radioM, 0, 0, null, null, null);
    }

    private static IFeature AgregarBarreno(IModelDoc2 swModel, IFeatureManager featMgr, Dictionary<string, object> p)
    {
        // Simplificado: corte circular pasante. Para barrenos con cabeza/broca/norma especifica,
        // usar el Hole Wizard real (IFeatureManager::HoleWizard5) -- pendiente, ver docs/ROADMAP.md.
        var diametroM = Convert.ToDouble(p["diametro_mm"]) / 1000.0;
        var xM = Convert.ToDouble(p.GetValueOrDefault("posicion_x_mm", 0.0)) / 1000.0;
        var yM = Convert.ToDouble(p.GetValueOrDefault("posicion_y_mm", 0.0)) / 1000.0;

        swModel.SketchManager.InsertSketch(true);
        swModel.SketchManager.CreateCircleByRadius(xM, yM, 0, diametroM / 2.0);
        swModel.SketchManager.InsertSketch(true);

        return (IFeature)featMgr.FeatureCut4(
            Sd: true, Flip: false, Dir: false,
            T1: (int)swEndConditions_e.swEndCondThroughAll, T2: (int)swEndConditions_e.swEndCondBlind,
            D1: 0, D2: 0,
            Dchk1: false, Dchk2: false, Ddir1: false, Ddir2: false,
            DAng1: 0, DAng2: 0, OffsetReverse1: false, OffsetReverse2: false,
            TranslateSurface1: false, TranslateSurface2: false, NormalCut: false,
            UseFeatScope: false, UseAutoSelect: true, AssemblyFeatureScope: false,
            AutoSelectComponents: true, PropagateFeatureToParts: false);
    }

    private static IFeature? UltimoFeature(IModelDoc2 swModel) =>
        (swModel.FeatureManager as IFeatureManager)?.GetFeatures(true)?.Cast<IFeature>()?.LastOrDefault();

    public void Dispose()
    {
        // Se deja la instancia de SolidWorks corriendo en background entre requests
        // (levantarla toma varios segundos); el servicio la cierra al apagarse el host,
        // no en cada Dispose() por request.
    }
}
