"""Almacen de jobs en memoria.

Suficiente para Fase 1 (un solo proceso, demo/desarrollo). Para produccion
multi-instancia esto se cambia por Redis/Postgres sin tocar el resto del
sistema -- ver docs/ROADMAP.md, Fase 3.
"""

from __future__ import annotations

import asyncio

from axiscam_orchestrator.agent.state import Job


class JobNoEncontradoError(LookupError):
    pass


class JobStore:
    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._lock = asyncio.Lock()

    async def guardar(self, job: Job) -> None:
        async with self._lock:
            self._jobs[job.id] = job

    async def obtener(self, job_id: str) -> Job:
        async with self._lock:
            job = self._jobs.get(job_id)
        if job is None:
            raise JobNoEncontradoError(job_id)
        return job

    async def listar(self) -> list[Job]:
        async with self._lock:
            return list(self._jobs.values())
