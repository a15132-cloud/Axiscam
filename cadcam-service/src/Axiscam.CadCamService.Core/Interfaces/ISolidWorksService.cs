using Axiscam.CadCamService.Core.Models;

namespace Axiscam.CadCamService.Core.Interfaces;

/// <summary>
/// Capa 4: automatizacion de SolidWorks. Dos implementaciones: la real
/// (Axiscam.CadCamService.SolidWorks, COM interop, solo corre en Windows con
/// SolidWorks instalado y licenciado) y la de simulacion
/// (Axiscam.CadCamService.Simulation, sin dependencias de Windows).
/// </summary>
public interface ISolidWorksService
{
    Task<BocetoResult> CrearBocetoAsync(CrearBocetoRequest request, CancellationToken ct = default);

    Task<ExtruirResult> ExtruirAsync(ExtruirRequest request, CancellationToken ct = default);

    Task<FeatureResult> AgregarFeatureAsync(AgregarFeatureRequest request, CancellationToken ct = default);

    Task<ExportarModeloResult> ExportarModeloAsync(ExportarModeloRequest request, CancellationToken ct = default);

    /// <summary>Ping real via COM para /health -- no solo "el proceso esta arriba".</summary>
    Task<bool> EstaConectadoAsync(CancellationToken ct = default);
}
