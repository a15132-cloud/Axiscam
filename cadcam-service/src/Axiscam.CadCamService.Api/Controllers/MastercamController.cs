using Axiscam.CadCamService.Core.Interfaces;
using Axiscam.CadCamService.Core.Models;
using Microsoft.AspNetCore.Mvc;

namespace Axiscam.CadCamService.Api.Controllers;

[ApiController]
[Route("mastercam")]
public sealed class MastercamController : ControllerBase
{
    private readonly IMastercamService _mastercam;

    public MastercamController(IMastercamService mastercam) => _mastercam = mastercam;

    [HttpPost("import")]
    public async Task<ActionResult<ImportarMastercamResult>> Importar(ImportarMastercamRequest request, CancellationToken ct)
        => Ok(await _mastercam.ImportarAsync(request, ct));

    [HttpPost("toolpaths")]
    public async Task<ActionResult<TrayectoriaResult>> GenerarTrayectoria(GenerarTrayectoriaRequest request, CancellationToken ct)
        => Ok(await _mastercam.GenerarTrayectoriaAsync(request, ct));

    [HttpPost("simulate")]
    public async Task<ActionResult<SimulacionResult>> Simular(SimularMaquinadoRequest request, CancellationToken ct)
        => Ok(await _mastercam.SimularMaquinadoAsync(request, ct));

    [HttpPost("post")]
    public async Task<ActionResult<GCodeResult>> ExportarCodigoG(ExportarGCodeRequest request, CancellationToken ct)
        => Ok(await _mastercam.ExportarCodigoGAsync(request, ct));
}
