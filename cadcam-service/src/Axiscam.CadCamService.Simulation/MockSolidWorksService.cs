using Axiscam.CadCamService.Core.Interfaces;
using Axiscam.CadCamService.Core.Models;
using Microsoft.Extensions.Logging;

namespace Axiscam.CadCamService.Simulation;

/// <summary>
/// Implementacion sintetica de <see cref="ISolidWorksService"/> sin ninguna
/// dependencia de Windows/COM. Genera respuestas con la misma forma que la
/// implementacion real para poder probar y demostrar todo el stack (orquestador
/// + frontend) sin un servidor Windows con SolidWorks licenciado.
/// </summary>
public sealed class MockSolidWorksService : ISolidWorksService
{
    private readonly ILogger<MockSolidWorksService> _logger;
    private readonly Dictionary<string, List<EntidadBoceto>> _bocetos = new();

    public MockSolidWorksService(ILogger<MockSolidWorksService> logger)
    {
        _logger = logger;
    }

    public Task<BocetoResult> CrearBocetoAsync(CrearBocetoRequest request, CancellationToken ct = default)
    {
        var bocetoId = NuevoId("sketch");
        _bocetos[bocetoId] = request.Geometria;
        _logger.LogInformation(
            "[sim] boceto {BocetoId} creado en plano {Plano} ({Entidades} entidades)",
            bocetoId, request.PlanoReferencia, request.Geometria.Count);

        return Task.FromResult(new BocetoResult(bocetoId, request.PlanoReferencia, request.Geometria.Count));
    }

    public Task<ExtruirResult> ExtruirAsync(ExtruirRequest request, CancellationToken ct = default)
    {
        var featureId = NuevoId("feat");
        _logger.LogInformation(
            "[sim] extrusion {FeatureId} desde {BocetoId}, {Distancia}mm, {Operacion}",
            featureId, request.BocetoId, request.DistanciaMm, request.Operacion);

        return Task.FromResult(
            new ExtruirResult(featureId, request.BocetoId, request.DistanciaMm, request.Operacion));
    }

    public Task<FeatureResult> AgregarFeatureAsync(AgregarFeatureRequest request, CancellationToken ct = default)
    {
        var featureId = NuevoId("feat");
        _logger.LogInformation("[sim] feature {FeatureId} tipo={Tipo}", featureId, request.Tipo);
        return Task.FromResult(new FeatureResult(featureId, request.Tipo));
    }

    public Task<ExportarModeloResult> ExportarModeloAsync(ExportarModeloRequest request, CancellationToken ct = default)
    {
        var archivoId = NuevoId("model");
        var extension = request.Formato.ToLowerInvariant();
        _logger.LogInformation("[sim] modelo exportado {ArchivoId} formato={Formato}", archivoId, request.Formato);

        return Task.FromResult(new ExportarModeloResult(
            ArchivoId: archivoId,
            Formato: request.Formato,
            UrlDescarga: $"/simulacion/archivos/{archivoId}.{extension}",
            UrlPreview3d: $"/simulacion/preview/{archivoId}"));
    }

    public Task<bool> EstaConectadoAsync(CancellationToken ct = default) => Task.FromResult(true);

    private static string NuevoId(string prefijo) => $"{prefijo}_{Guid.NewGuid():N}"[..(prefijo.Length + 11)];
}
