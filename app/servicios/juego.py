"""Reglas de negocio para las partidas y el registro de intentos."""

from datetime import datetime
from typing import Self

from pydantic import BaseModel, Field, model_validator
from sqlmodel import Session, select

from app.modelos import Actividad, Intento, Nino, Pregunta
from app.servicios.fechas import ahora_colombia


class PreguntaJuego(BaseModel):
    id: int
    enunciado: str
    opciones: list[str]


class ActividadJuego(BaseModel):
    id: int
    titulo: str
    descripcion: str
    preguntas: list[PreguntaJuego]


class ActividadResumen(BaseModel):
    id: int
    titulo: str
    descripcion: str
    orden: int


class RespuestaDatos(BaseModel):
    pregunta_id: int
    respuesta: str = Field(min_length=1)


class Retroalimentacion(BaseModel):
    correcta: bool
    respuesta_correcta: str


class IntentoDatos(BaseModel):
    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def validar_aciertos(self) -> Self:
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden superar el total de preguntas.")
        return self


class IntentoRespuesta(BaseModel):
    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: float
    fecha: datetime


def listar_actividades(sesion: Session) -> list[ActividadResumen]:
    """Devuelve el resumen de actividades en el orden establecido."""
    actividades = sesion.exec(
        select(Actividad).order_by(Actividad.orden, Actividad.id)
    ).all()
    return [
        ActividadResumen(
            id=actividad.id,
            titulo=actividad.titulo,
            descripcion=actividad.descripcion,
            orden=actividad.orden,
        )
        for actividad in actividades
    ]


def obtener_actividad_juego(
    sesion: Session, actividad_id: int
) -> ActividadJuego | None:
    """Devuelve una actividad para jugar, sin incluir las respuestas correctas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad_id)
        .order_by(Pregunta.id)
    ).all()
    return ActividadJuego(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        preguntas=[
            PreguntaJuego(
                id=pregunta.id,
                enunciado=pregunta.enunciado,
                opciones=pregunta.opciones,
            )
            for pregunta in preguntas
        ],
    )


def revisar_respuesta(
    sesion: Session, actividad_id: int, datos: RespuestaDatos
) -> Retroalimentacion | None:
    """Compara la respuesta elegida con la pregunta de la actividad indicada."""
    pregunta = sesion.exec(
        select(Pregunta).where(
            Pregunta.id == datos.pregunta_id,
            Pregunta.actividad_id == actividad_id,
        )
    ).first()
    if pregunta is None:
        return None

    return Retroalimentacion(
        correcta=datos.respuesta == pregunta.respuesta_correcta,
        respuesta_correcta=pregunta.respuesta_correcta,
    )


def registrar_intento(
    sesion: Session, nino: Nino, datos: IntentoDatos
) -> IntentoRespuesta | None:
    """Guarda el resultado de una actividad completada por el niño."""
    actividad = sesion.get(Actividad, datos.actividad_id)
    if actividad is None:
        return None

    intento = Intento(
        nino_id=nino.id,
        actividad_id=datos.actividad_id,
        aciertos=datos.aciertos,
        total=datos.total,
        duracion_segundos=datos.duracion_segundos,
        fecha=ahora_colombia(),
    )
    sesion.add(intento)
    sesion.commit()
    sesion.refresh(intento)
    return IntentoRespuesta(
        id=intento.id,
        actividad_id=intento.actividad_id,
        aciertos=intento.aciertos,
        total=intento.total,
        porcentaje=intento.aciertos / intento.total * 100,
        fecha=intento.fecha,
    )
