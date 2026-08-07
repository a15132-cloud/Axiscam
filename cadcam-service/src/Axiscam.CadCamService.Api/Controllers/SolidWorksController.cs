using Axiscam.CadCamService.Core.Interfaces;
using Axiscam.CadCamService.Core.Models;
using Microsoft.AspNetCore.Mvc;

namespace Axiscam.CadCamService.Api.Controllers;

[ApiController]
[Route("solidworks")]
public sealed class SolidWorksController : ControllerBase
{
    private readonly ISolidWorksService _solidWorks;

    public SolidWorksController(ISolidWorksService solidWorks) => _solidWorks = solidWorks;

    [HttpPost("sketches")]
    public async Task<ActionResult<BocetoResult>> CrearBoceto(CrearBocetoRequest request, CancellationToken ct)
        => Ok(await _solidWorks.CrearBocetoAsync(request, ct));

    [HttpPost("features/extrude")]
    public async Task<ActionResult<ExtruirResult>> Extruir(ExtruirRequest request, CancellationToken ct)
        => Ok(await _solidWorks.ExtruirAsync(request, ct));

    [HttpPost("features")]
    public async Task<ActionResult<FeatureResult>> AgregarFeature(AgregarFeatureRequest request, CancellationToken ct)
        => Ok(await _solidWorks.AgregarFeatureAsync(request, ct));

    [HttpPost("export")]
    public async Task<ActionResult<ExportarModeloResult>> ExportarModelo(ExportarModeloRequest request, CancellationToken ct)
        => Ok(await _solidWorks.ExportarModeloAsync(request, ct));
}
