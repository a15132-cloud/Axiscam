using Axiscam.CadCamService.Core.Models;
using Axiscam.CadCamService.Simulation;
using Microsoft.Extensions.Logging.Abstractions;
using Xunit;

namespace Axiscam.CadCamService.Tests;

public class MockSolidWorksServiceTests
{
    private readonly MockSolidWorksService _service = new(NullLogger<MockSolidWorksService>.Instance);

    [Fact]
    public async Task CrearBoceto_devuelve_id_y_cuenta_entidades()
    {
        var request = new CrearBocetoRequest(
            "XY",
            new List<EntidadBoceto>
            {
                new("rectangulo", new Dictionary<string, object> { ["ancho_mm"] = 100.0, ["alto_mm"] = 50.0 }),
            });

        var result = await _service.CrearBocetoAsync(request);

        Assert.StartsWith("sketch_", result.BocetoId);
        Assert.Equal("XY", result.PlanoReferencia);
        Assert.Equal(1, result.Entidades);
    }

    [Fact]
    public async Task Extruir_conserva_boceto_id_y_distancia()
    {
        var result = await _service.ExtruirAsync(new ExtruirRequest("sketch_abc123", 10.0, "agregar_material"));

        Assert.Equal("sketch_abc123", result.BocetoId);
        Assert.Equal(10.0, result.DistanciaMm);
        Assert.Equal("agregar_material", result.Operacion);
    }

    [Fact]
    public async Task ExportarModelo_genera_url_de_descarga_con_extension_correcta()
    {
        var result = await _service.ExportarModeloAsync(new ExportarModeloRequest("STEP"));

        Assert.EndsWith(".step", result.UrlDescarga);
        Assert.NotNull(result.UrlPreview3d);
    }

    [Fact]
    public async Task EstaConectado_siempre_true_en_modo_simulacion()
    {
        Assert.True(await _service.EstaConectadoAsync());
    }
}
