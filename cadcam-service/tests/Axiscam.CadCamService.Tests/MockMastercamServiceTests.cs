using Axiscam.CadCamService.Core.Models;
using Axiscam.CadCamService.Simulation;
using Microsoft.Extensions.Logging.Abstractions;
using Xunit;

namespace Axiscam.CadCamService.Tests;

public class MockMastercamServiceTests
{
    private readonly MockMastercamService _service = new(NullLogger<MockMastercamService>.Instance);

    [Fact]
    public async Task Importar_devuelve_sesion_ligada_al_archivo()
    {
        var result = await _service.ImportarAsync(new ImportarMastercamRequest("model_abc123"));

        Assert.StartsWith("mc_", result.SesionMastercamId);
        Assert.Equal("model_abc123", result.ArchivoId);
    }

    [Fact]
    public async Task GenerarTrayectoria_devuelve_tiempo_estimado_positivo()
    {
        var result = await _service.GenerarTrayectoriaAsync(
            new GenerarTrayectoriaRequest("Dynamic Mill (Pocket)", "fresa_plana_carburo_10mm", "Aluminio 6061"));

        Assert.True(result.TiempoEstimadoMin > 0);
        Assert.Equal("Dynamic Mill (Pocket)", result.Estrategia);
        Assert.Empty(result.Advertencias);
    }

    [Fact]
    public async Task Simular_no_reporta_colisiones_en_modo_simulacion()
    {
        var result = await _service.SimularMaquinadoAsync(new SimularMaquinadoRequest("mc_abc123"));

        Assert.False(result.ColisionesDetectadas);
        Assert.True(result.TiempoCicloEstimadoMin > 0);
    }

    [Fact]
    public async Task ExportarCodigoG_incluye_postprocesador_en_el_preview()
    {
        var result = await _service.ExportarCodigoGAsync(new ExportarGCodeRequest("mc_abc123", "haas_vf2_mill"));

        Assert.Equal("haas_vf2_mill", result.Postprocesador);
        Assert.Contains("haas_vf2_mill", result.Preview);
        Assert.Contains("M30", result.Preview);
    }
}
