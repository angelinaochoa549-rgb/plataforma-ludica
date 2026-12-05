"""Reglas de negocio para gestionar actividades y sus preguntas."""

from typing import Self

from pydantic import BaseModel, Field, field_validator, model_validator
from sqlmodel import Session, select

from app.modelos import Actividad, Pregunta


class PreguntaDatos(BaseModel):
    enunciado: str = Field(min_length=1)
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @model_validator(mode="after")
    def validar_respuesta_correcta(self) -> Self:
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class ActividadDatos(BaseModel):
    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int
    preguntas: list[PreguntaDatos] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo(cls, valor: str) -> str:
        if not valor.strip():
            raise ValueError("El título no puede estar vacío.")
        return valor


class PreguntaRespuesta(BaseModel):
    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str


class ActividadRespuesta(BaseModel):
    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaRespuesta]


def _respuesta_actividad(sesion: Session, actividad: Actividad) -> ActividadRespuesta:
    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad.id)
        .order_by(Pregunta.id)
    ).all()
    return ActividadRespuesta(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        orden=actividad.orden,
        preguntas=[
            PreguntaRespuesta(
                id=pregunta.id,
                enunciado=pregunta.enunciado,
                opciones=pregunta.opciones,
                respuesta_correcta=pregunta.respuesta_correcta,
            )
            for pregunta in preguntas
        ],
    )


def listar_actividades(sesion: Session) -> list[ActividadRespuesta]:
    """Devuelve las actividades ordenadas por orden e incluye sus preguntas."""
    actividades = sesion.exec(
        select(Actividad).order_by(Actividad.orden, Actividad.id)
    ).all()
    return [_respuesta_actividad(sesion, actividad) for actividad in actividades]


def obtener_actividad(sesion: Session, actividad_id: int) -> ActividadRespuesta | None:
    """Busca una actividad por su identificador."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    return _respuesta_actividad(sesion, actividad)


def crear_actividad(sesion: Session, datos: ActividadDatos) -> ActividadRespuesta:
    """Crea una actividad con sus preguntas."""
    actividad = Actividad(
        titulo=datos.titulo,
        descripcion=datos.descripcion,
        orden=datos.orden,
    )
    sesion.add(actividad)
    sesion.flush()

    for datos_pregunta in datos.preguntas:
        sesion.add(
            Pregunta(
                enunciado=datos_pregunta.enunciado,
                opciones=datos_pregunta.opciones,
                respuesta_correcta=datos_pregunta.respuesta_correcta,
                actividad_id=actividad.id,
            )
        )

    sesion.commit()
    sesion.refresh(actividad)
    return _respuesta_actividad(sesion, actividad)


def actualizar_actividad(
    sesion: Session, actividad_id: int, datos: ActividadDatos
) -> ActividadRespuesta | None:
    """Reemplaza los datos de una actividad y sus preguntas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    actividad.titulo = datos.titulo
    actividad.descripcion = datos.descripcion
    actividad.orden = datos.orden

    preguntas_existentes = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas_existentes:
        sesion.delete(pregunta)

    for datos_pregunta in datos.preguntas:
        sesion.add(
            Pregunta(
                enunciado=datos_pregunta.enunciado,
                opciones=datos_pregunta.opciones,
                respuesta_correcta=datos_pregunta.respuesta_correcta,
                actividad_id=actividad_id,
            )
        )

    sesion.add(actividad)
    sesion.commit()
    sesion.refresh(actividad)
    return _respuesta_actividad(sesion, actividad)


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    """Elimina una actividad y sus preguntas; indica si existía."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return False

    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas:
        sesion.delete(pregunta)
    sesion.delete(actividad)
    sesion.commit()
    return True
