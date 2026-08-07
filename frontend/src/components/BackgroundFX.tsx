/**
 * Fondo estatico, deliberadamente minimo: una sola textura de "plano tecnico"
 * a muy baja opacidad, sin animacion ni orbes de luz. Server component -- no
 * necesita JS en el cliente.
 */
export function BackgroundFX() {
  return (
    <div className="fixed inset-0 -z-10 bg-[var(--background)]">
      <div className="bg-blueprint absolute inset-0 opacity-40" aria-hidden />
    </div>
  );
}
