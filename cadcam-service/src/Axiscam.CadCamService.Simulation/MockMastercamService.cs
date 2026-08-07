using Axiscam.CadCamService.Core.Interfaces;
using Axiscam.CadCamService.Core.Models;
using Microsoft.Extensions.Logging;

namespace Axiscam.CadCamService.Simulation;

/// <summary>
/// Implementacion sintetica de <see cref="IMastercamService"/>, contraparte de
/// <see cref="MockSolidWorksService"/>. Ver esa clase para el porque de este mock.
/// </summary>
public sealed class MockMastercamService : IMastercamService
{
    private readonly ILogger<MockMastercamService> _logger;

    public MockMastercamService(ILogger<MockMastercamService> logger)
    {
        _logger = logger;
    }

    public Task<ImportarMastercamResult> ImportarAsync(ImportarMastercamRequest request, CancellationToken ct = default)
    {
        var sesionId = NuevoId("mc");
        _logger.LogInformation("[sim] mastercam import sesion={SesionId} archivo={ArchivoId}", sesionId, request.ArchivoId);
        return Task.FromResult(new ImportarMastercamResult(sesionId, request.ArchivoId));
    }

    public Task<TrayectoriaResult> GenerarTrayectoriaAsync(GenerarTrayectoriaRequest request, CancellationToken ct = default)
    {
        var trayectoriaId = NuevoId("toolpath");
        _logger.LogInformation(
            "[sim] trayectoria {TrayectoriaId} estrategia={Estrategia} herramienta={Herramienta} material={Material}",
            trayectoriaId, request.Estrategia, request.Herramienta, request.Material);

        var tiempoEstimado = Math.Round(2.5 + (Math.Abs(trayectoriaId.GetHashCode()) % 50) / 10.0, 1);

        return Task.FromResult(new TrayectoriaResult(
            trayectoriaId, request.Estrategia, request.Herramienta, tiempoEstimado, new List<string>()));
    }

    public Task<SimulacionResult> SimularMaquinadoAsync(SimularMaquinadoRequest request, CancellationToken ct = default)
    {
        var simulacionId = NuevoId("simul");
        _logger.LogInformation("[sim] simulacion {SimulacionId} de sesion {SesionId}", simulacionId, request.SesionMastercamId);

        var tiempoCiclo = Math.Round(3.0 + (Math.Abs(simulacionId.GetHashCode()) % 80) / 10.0, 1);

        return Task.FromResult(new SimulacionResult(
            SimulacionId: simulacionId,
            UrlVideoPreview: $"/simulacion/video/{simulacionId}.mp4",
            ColisionesDetectadas: false,
            TiempoCicloEstimadoMin: tiempoCiclo,
            Resumen: "Simulacion sintetica (modo simulation): sin colisiones detectadas, " +
                     "recorridos de aproximacion y retraccion dentro de parametros normales."));
    }

    public Task<GCodeResult> ExportarCodigoGAsync(ExportarGCodeRequest request, CancellationToken ct = default)
    {
        var gcodeId = NuevoId("gcode");
        var preview =
            "%\n" +
            "O0001 (AXISCAM - SIMULACION)\n" +
            $"(POSTPROCESADOR: {request.Postprocesador})\n" +
            "G20 G17 G40 G49 G80 G90\n" +
            "T1 M06\n" +
            "G00 G90 X0. Y0.\n" +
            "G43 H01 Z1.\n" +
            "S8000 M03\n" +
            "G01 Z-1. F20.\n" +
            $"... (gcode de ejemplo truncado, sesion={request.SesionMastercamId}) ...\n" +
            "M30\n" +
            "%\n";

        _logger.LogInformation("[sim] gcode {GcodeId} postprocesador={Postprocesador}", gcodeId, request.Postprocesador);

        return Task.FromResult(new GCodeResult(gcodeId, request.Postprocesador, $"/simulacion/gcode/{gcodeId}.nc", 248, preview));
    }

    public Task<bool> EstaConectadoAsync(CancellationToken ct = default) => Task.FromResult(true);

    private static string NuevoId(string prefijo) => $"{prefijo}_{Guid.NewGuid():N}"[..(prefijo.Length + 11)];
}
