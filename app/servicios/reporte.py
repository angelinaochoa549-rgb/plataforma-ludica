"""Reglas de negocio para el reporte de progreso del docente."""

from pydantic import BaseModel
from sqlalchemy import func
from sqlmodel import Session, select

from app.modelos import Intento, Nino


class ReporteNino(BaseModel):
    nino_id: int
    alias: str
    avatar: str
    intentos: int
    actividades_completadas: int
    tiempo_juego_segundos: int


def obtener_reporte(sesion: Session, alias: str | None = None) -> list[ReporteNino]:
    """Devuelve el progreso agregado de cada niño, ordenado por alias."""
    consulta = (
        select(
            Nino.id.label("nino_id"),
            Nino.alias,
            Nino.avatar,
            func.count(Intento.id).label("intentos"),
            func.count(func.distinct(Intento.actividad_id)).label(
                "actividades_completadas"
            ),
            func.coalesce(func.sum(Intento.duracion_segundos), 0).label(
                "tiempo_juego_segundos"
            ),
        )
        .outerjoin(Intento, Intento.nino_id == Nino.id)
        .group_by(Nino.id, Nino.alias, Nino.avatar)
        .order_by(Nino.alias)
    )
    texto_filtro = alias.casefold() if alias is not None else None
    filas = sesion.exec(consulta).all()

    return [
        ReporteNino(
            nino_id=fila.nino_id,
            alias=fila.alias,
            avatar=fila.avatar,
            intentos=fila.intentos,
            actividades_completadas=fila.actividades_completadas,
            tiempo_juego_segundos=fila.tiempo_juego_segundos,
        )
        for fila in filas
        if texto_filtro is None or texto_filtro in fila.alias.casefold()
    ]
