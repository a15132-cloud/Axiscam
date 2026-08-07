namespace Axiscam.CadCamService.Core.Models;

/// <summary>
/// Un postprocesador de Mastercam configurado para una maquina/control especifico.
/// Axiscam es adaptable a cualquier taller con SolidWorks+Mastercam: cada cliente
/// registra aqui los postprocesadores de sus propias maquinas (ver
/// config/postprocesadores.json). "haas_vf2_mill" es el default para el taller
/// piloto (Haas VF-2), pero no esta hardcodeado en el codigo.
/// </summary>
public sealed record Postprocesador(
    string Id,
    string NombreMaquina,
    string Controlador,
    string TipoMaquina,
    string ArchivoPost);
