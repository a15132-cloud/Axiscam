import type { JobDetalle } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

class AxiscamApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
    this.name = "AxiscamApiError";
  }
}

async function parseOrThrow(response: Response): Promise<JobDetalle> {
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      detail = body.detail ?? detail;
    } catch {
      // el body no era JSON, nos quedamos con statusText
    }
    throw new AxiscamApiError(detail, response.status);
  }
  return response.json();
}

export async function crearJob(file: File, instrucciones: string): Promise<JobDetalle> {
  const form = new FormData();
  form.append("file", file);
  form.append("instrucciones", instrucciones);

  const response = await fetch(`${API_URL}/jobs`, { method: "POST", body: form });
  return parseOrThrow(response);
}

export async function obtenerJob(jobId: string): Promise<JobDetalle> {
  const response = await fetch(`${API_URL}/jobs/${jobId}`);
  return parseOrThrow(response);
}

async function confirmarGate(
  jobId: string,
  gate: "gate1" | "gate2" | "gate3",
  aprobado: boolean,
  comentario?: string,
): Promise<JobDetalle> {
  const response = await fetch(`${API_URL}/jobs/${jobId}/${gate}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ aprobado, comentario: comentario || null }),
  });
  return parseOrThrow(response);
}

export const confirmarPlano = (jobId: string, aprobado: boolean, comentario?: string) =>
  confirmarGate(jobId, "gate1", aprobado, comentario);

export const confirmarModelo = (jobId: string, aprobado: boolean, comentario?: string) =>
  confirmarGate(jobId, "gate2", aprobado, comentario);

export const confirmarGcode = (jobId: string, aprobado: boolean, comentario?: string) =>
  confirmarGate(jobId, "gate3", aprobado, comentario);

export async function enviarMensaje(jobId: string, mensaje: string): Promise<JobDetalle> {
  const response = await fetch(`${API_URL}/jobs/${jobId}/mensaje`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mensaje }),
  });
  return parseOrThrow(response);
}

export { AxiscamApiError };
