using Axiscam.CadCamService.Core.Interfaces;
using Axiscam.CadCamService.Simulation;
#if AXISCAM_WINDOWS_CADCAM
using Axiscam.CadCamService.SolidWorks;
using Axiscam.CadCamService.Mastercam;
#endif

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();

var cadCamMode = builder.Configuration["Axiscam:CadCamMode"] ?? "simulation";

if (cadCamMode == "solidworks_mastercam")
{
#if AXISCAM_WINDOWS_CADCAM
    builder.Services.Configure<SolidWorksOptions>(builder.Configuration.GetSection("Axiscam:SolidWorks"));
    builder.Services.Configure<MastercamOptions>(builder.Configuration.GetSection("Axiscam:Mastercam"));
    builder.Services.AddSingleton<ISolidWorksService, SolidWorksService>();
    builder.Services.AddHttpClient<IMastercamService, MastercamService>();
#else
    throw new InvalidOperationException(
        "Axiscam:CadCamMode='solidworks_mastercam' pero este build no incluye las " +
        "implementaciones reales (AXISCAM_WINDOWS_CADCAM no definido -- solo se compilan " +
        "en Windows). Recompila en el servidor Windows con SolidWorks/Mastercam instalados, " +
        "o usa CadCamMode='simulation' para desarrollo. Ver docs/WINDOWS_SETUP.md.");
#endif
}
else
{
    builder.Services.AddSingleton<ISolidWorksService, MockSolidWorksService>();
    builder.Services.AddSingleton<IMastercamService, MockMastercamService>();
}

var app = builder.Build();

app.Logger.LogInformation("Axiscam.CadCamService.Api arrancando en modo CadCamMode={Mode}", cadCamMode);

app.MapControllers();
app.MapGet("/health", async (ISolidWorksService sw, IMastercamService mc) =>
{
    var swOk = await sw.EstaConectadoAsync();
    var mcOk = await mc.EstaConectadoAsync();
    var status = swOk && mcOk ? "ok" : "degraded";
    return Results.Ok(new
    {
        status,
        cadCamMode,
        solidworks = swOk ? "connected" : "disconnected",
        mastercam = mcOk ? "connected" : "disconnected",
    });
});

app.Run();
