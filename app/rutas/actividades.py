"""Endpoints para gestionar actividades del curso."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente
from app.rutas.dependencias import docente_actual
from app.servicios import actividades as servicio

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])
DocenteDep = Annotated[Docente, Depends(docente_actual)]


@router.get("", response_model=list[servicio.ActividadRespuesta])
def listar_actividades(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> list[servicio.ActividadRespuesta]:
    """Lista las actividades y sus preguntas."""
    return servicio.listar_actividades(sesion)


@router.post(
    "",
    response_model=servicio.ActividadRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear_actividad(
    datos: servicio.ActividadDatos,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    _: DocenteDep,
) -> servicio.ActividadRespuesta:
    """Crea una actividad junto con sus preguntas."""
    return servicio.crear_actividad(sesion, datos)


@router.get("/{actividad_id}", response_model=servicio.ActividadRespuesta)
def obtener_actividad(
    actividad_id: int,
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> servicio.ActividadRespuesta:
    """Devuelve una actividad por su identificador."""
    actividad = servicio.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return actividad


@router.put("/{actividad_id}", response_model=servicio.ActividadRespuesta)
def actualizar_actividad(
    actividad_id: int,
    datos: servicio.ActividadDatos,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    _: DocenteDep,
) -> servicio.ActividadRespuesta:
    """Reemplaza los datos de una actividad y sus preguntas."""
    actividad = servicio.actualizar_actividad(sesion, actividad_id, datos)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_actividad(
    actividad_id: int,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    _: DocenteDep,
) -> Response:
    """Elimina una actividad y sus preguntas."""
    if not servicio.eliminar_actividad(sesion, actividad_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
