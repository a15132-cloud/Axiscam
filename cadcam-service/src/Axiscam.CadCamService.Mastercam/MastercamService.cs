using System.Net.Http.Json;
using Axiscam.CadCamService.Core.Interfaces;
using Axiscam.CadCamService.Core.Models;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Options;

namespace Axiscam.CadCamService.Mastercam;

public sealed class MastercamOptions
{
    /// <summary>
    /// URL local del "hook bridge": un add-in NET-Hook corriendo DENTRO de
    /// Mastercam.exe (ver mastercam-hook/README.md) que expone estas mismas
    /// operaciones via HTTP loopback. Mastercam.exe debe estar corriendo con
    /// ese hook cargado para que esto funcione.
    /// </summary>
    public string HookBridgeUrl { get; set; } = "http://127.0.0.1:5271";
}

/// <summary>
/// Implementacion REAL de <see cref="IMastercamService"/>.
///
/// El SDK NET-Hooks de Mastercam se ejecuta IN-PROCESS dentro de Mastercam.exe
/// (a diferencia de SolidWorks, que expone un servidor COM al que cualquier
/// proceso externo se conecta). Por eso esta clase NO llama al SDK de Mastercam
/// directamente: es un cliente HTTP hacia un pequeno add-in ("hook bridge") que
/// si corre dentro de Mastercam.exe y usa el SDK real para ejecutar cada
/// operacion. El contrato HTTP esperado del bridge esta documentado en
/// mastercam-hook/README.md junto con el esqueleto del add-in.
/// </summary>
public sealed class MastercamService : IMastercamService
{
    private readonly HttpClient _http;
    private readonly ILogger<MastercamService> _logger;

    public MastercamService(HttpClient http, IOptions<MastercamOptions> options, ILogger<MastercamService> logger)
    {
        _http = http;
        _http.BaseAddress = new Uri(options.Value.HookBridgeUrl);
        _logger = logger;
    }

    public async Task<ImportarMastercamResult> ImportarAsync(ImportarMastercamRequest request, CancellationToken ct = default)
    {
        _logger.LogInformation("Importando a Mastercam: {ArchivoId}", request.ArchivoId);
        var response = await _http.PostAsJsonAsync("/hook/importar", request, ct);
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<ImportarMastercamResult>(cancellationToken: ct))!;
    }

    public async Task<TrayectoriaResult> GenerarTrayectoriaAsync(GenerarTrayectoriaRequest request, CancellationToken ct = default)
    {
        _logger.LogInformation(
            "Generando trayectoria: estrategia={Estrategia} herramienta={Herramienta}",
            request.Estrategia, request.Herramienta);
        var response = await _http.PostAsJsonAsync("/hook/trayectoria", request, ct);
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<TrayectoriaResult>(cancellationToken: ct))!;
    }

    public async Task<SimulacionResult> SimularMaquinadoAsync(SimularMaquinadoRequest request, CancellationToken ct = default)
    {
        _logger.LogInformation("Simulando maquinado de sesion {SesionId}", request.SesionMastercamId);
        var response = await _http.PostAsJsonAsync("/hook/simular", request, ct);
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<SimulacionResult>(cancellationToken: ct))!;
    }

    public async Task<GCodeResult> ExportarCodigoGAsync(ExportarGCodeRequest request, CancellationToken ct = default)
    {
        _logger.LogInformation(
            "Exportando codigo G, sesion={SesionId} postprocesador={Post}",
            request.SesionMastercamId, request.Postprocesador);
        var response = await _http.PostAsJsonAsync("/hook/postprocesar", request, ct);
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<GCodeResult>(cancellationToken: ct))!;
    }

    public async Task<bool> EstaConectadoAsync(CancellationToken ct = default)
    {
        try
        {
            var response = await _http.GetAsync("/hook/health", ct);
            return response.IsSuccessStatusCode;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Hook bridge de Mastercam no responde en {Url}", _http.BaseAddress);
            return false;
        }
    }
}
