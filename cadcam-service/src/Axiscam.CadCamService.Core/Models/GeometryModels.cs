namespace Axiscam.CadCamService.Core.Models;

/// <summary>Una entidad de boceto 2D pedida por el orquestador (Capa 2).</summary>
public sealed record EntidadBoceto(string Tipo, Dictionary<string, object> Parametros);

public sealed record CrearBocetoRequest(string PlanoReferencia, List<EntidadBoceto> Geometria);

public sealed record BocetoResult(string BocetoId, string PlanoReferencia, int Entidades);

public sealed record ExtruirRequest(string BocetoId, double DistanciaMm, string Operacion = "agregar_material");

public sealed record ExtruirResult(string FeatureId, string BocetoId, double DistanciaMm, string Operacion);

public sealed record AgregarFeatureRequest(string Tipo, Dictionary<string, object> Parametros);

public sealed record FeatureResult(string FeatureId, string Tipo);

public sealed record ExportarModeloRequest(string Formato);

public sealed record ExportarModeloResult(
    string ArchivoId,
    string Formato,
    string UrlDescarga,
    string? UrlPreview3d);
