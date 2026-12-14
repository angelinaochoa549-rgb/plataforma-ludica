"""Dependencias compartidas por las rutas."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente, Nino
from app.servicios import docentes as servicio_docentes
from app.servicios import ninos as servicio_ninos

SesionDep = Annotated[Session, Depends(obtener_sesion)]


def docente_actual(request: Request, sesion: SesionDep) -> Docente:
    """Obtiene el docente de la sesión o responde que no hay una sesión activa."""
    docente_id = request.session.get("docente_id")
    docente = (
        servicio_docentes.obtener_docente(sesion, docente_id)
        if isinstance(docente_id, int)
        else None
    )
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No hay un docente en la sesión.",
        )
    return docente


def nino_actual(request: Request, sesion: SesionDep) -> Nino:
    """Obtiene el niño de la sesión o responde que no hay una sesión activa."""
    nino_id = request.session.get("nino_id")
    nino = (
        servicio_ninos.obtener_nino(sesion, nino_id)
        if isinstance(nino_id, int)
        else None
    )
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No hay un niño en la sesión.",
        )
    return nino
