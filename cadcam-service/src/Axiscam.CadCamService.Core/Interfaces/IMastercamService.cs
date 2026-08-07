using Axiscam.CadCamService.Core.Models;

namespace Axiscam.CadCamService.Core.Interfaces;

/// <summary>
/// Capa 4: automatizacion de Mastercam (NET-Hooks SDK). Ver
/// Axiscam.CadCamService.Mastercam (real) y Axiscam.CadCamService.Simulation (mock).
/// </summary>
public interface IMastercamService
{
    Task<ImportarMastercamResult> ImportarAsync(ImportarMastercamRequest request, CancellationToken ct = default);

    Task<TrayectoriaResult> GenerarTrayectoriaAsync(GenerarTrayectoriaRequest request, CancellationToken ct = default);

    Task<SimulacionResult> SimularMaquinadoAsync(SimularMaquinadoRequest request, CancellationToken ct = default);

    Task<GCodeResult> ExportarCodigoGAsync(ExportarGCodeRequest request, CancellationToken ct = default);

    Task<bool> EstaConectadoAsync(CancellationToken ct = default);
}
