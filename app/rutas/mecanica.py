"""Endpoints de la mecánica Memoria de parejas."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import select

from app.modelos import Actividad, Nino, Pregunta
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import mecanica as servicio_mecanica

router = APIRouter(tags=["Memoria de parejas"])
NinoDep = Annotated[Nino, Depends(nino_actual)]


class ResultadoParejaDatos(BaseModel):
    pregunta_id: int
    primer_intento: bool


class ResultadoParejaRespuesta(BaseModel):
    pregunta_id: int
    fallos: int


class ParejaTablero(BaseModel):
    pregunta_id: int
    enunciado: str
    respuesta: str


class TableroRespuesta(BaseModel):
    parejas: list[ParejaTablero]


@router.post(
    "/api/memoria/resultado",
    response_model=ResultadoParejaRespuesta,
)
def registrar_resultado(
    datos: ResultadoParejaDatos,
    sesion: SesionDep,
    nino: NinoDep,
) -> ResultadoParejaRespuesta:
    """Registra el resultado de descubrir o fallar una pareja."""
    pregunta = sesion.get(Pregunta, datos.pregunta_id)
    if pregunta is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    if datos.primer_intento:
        fallos = servicio_mecanica.registrar_acierto_primer_intento(
            sesion, nino.id, datos.pregunta_id
        )
    else:
        fallos = servicio_mecanica.registrar_fallo(sesion, nino.id, datos.pregunta_id)
    return ResultadoParejaRespuesta(pregunta_id=datos.pregunta_id, fallos=fallos)


@router.get(
    "/api/actividades/{actividad_id}/tablero",
    response_model=TableroRespuesta,
)
def obtener_tablero(
    actividad_id: int,
    sesion: SesionDep,
    nino: NinoDep,
) -> TableroRespuesta:
    """Devuelve las parejas de una actividad en el orden del tablero."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    ids_preguntas = servicio_mecanica.seleccionar_parejas(
        sesion, nino.id, actividad_id
    )
    preguntas = {
        pregunta.id: pregunta
        for pregunta in sesion.exec(
            select(Pregunta).where(Pregunta.id.in_(ids_preguntas))
        ).all()
    }
    return TableroRespuesta(
        parejas=[
            ParejaTablero(
                pregunta_id=pregunta_id,
                enunciado=preguntas[pregunta_id].enunciado,
                respuesta=preguntas[pregunta_id].respuesta_correcta,
            )
            for pregunta_id in ids_preguntas
        ]
    )
