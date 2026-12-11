"""Endpoints de la API para jugar y registrar intentos."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import juego as servicio

router = APIRouter(tags=["Juego"])

NinoDep = Annotated[Nino, Depends(nino_actual)]


@router.get(
    "/api/actividades/{actividad_id}/jugar",
    response_model=servicio.ActividadJuego,
)
def obtener_actividad(
    actividad_id: int,
    sesion: SesionDep,
    _: NinoDep,
) -> servicio.ActividadJuego:
    """Entrega las preguntas sin revelar sus respuestas correctas."""
    actividad = servicio.obtener_actividad_juego(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return actividad


@router.post(
    "/api/actividades/{actividad_id}/respuestas",
    response_model=servicio.Retroalimentacion,
)
def responder_pregunta(
    actividad_id: int,
    datos: servicio.RespuestaDatos,
    sesion: SesionDep,
    _: NinoDep,
) -> servicio.Retroalimentacion:
    """Comprueba una respuesta y devuelve retroalimentación inmediata."""
    retroalimentacion = servicio.revisar_respuesta(sesion, actividad_id, datos)
    if retroalimentacion is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return retroalimentacion


@router.post(
    "/api/intentos",
    response_model=servicio.IntentoRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear_intento(
    datos: servicio.IntentoDatos,
    sesion: SesionDep,
    nino: NinoDep,
) -> servicio.IntentoRespuesta:
    """Registra el resultado completo de una actividad."""
    intento = servicio.registrar_intento(sesion, nino, datos)
    if intento is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return intento
