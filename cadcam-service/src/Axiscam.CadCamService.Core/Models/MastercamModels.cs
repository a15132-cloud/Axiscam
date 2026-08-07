namespace Axiscam.CadCamService.Core.Models;

public sealed record ImportarMastercamRequest(string ArchivoId);

public sealed record ImportarMastercamResult(string SesionMastercamId, string ArchivoId);

public sealed record GenerarTrayectoriaRequest(string Estrategia, string Herramienta, string Material);

public sealed record TrayectoriaResult(
    string TrayectoriaId,
    string Estrategia,
    string HerramientaId,
    double TiempoEstimadoMin,
    List<string> Advertencias);

public sealed record SimularMaquinadoRequest(string SesionMastercamId);

public sealed record SimulacionResult(
    string SimulacionId,
    string? UrlVideoPreview,
    bool ColisionesDetectadas,
    double TiempoCicloEstimadoMin,
    string Resumen);

public sealed record ExportarGCodeRequest(string SesionMastercamId, string Postprocesador);

public sealed record GCodeResult(
    string GcodeId,
    string Postprocesador,
    string UrlDescarga,
    int NumeroLineas,
    string Preview);
