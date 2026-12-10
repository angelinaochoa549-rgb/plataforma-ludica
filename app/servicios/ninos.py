"""Reglas de negocio para la entrada y sesión de los niños."""

from typing import Literal

from pydantic import BaseModel
from sqlmodel import Session, select

from app.modelos import Clase, Nino

Avatar = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class IngresoDatos(BaseModel):
    codigo: str
    nino_id: int
    avatar: Avatar


class NinoRespuesta(BaseModel):
    id: int
    alias: str
    avatar: str


def obtener_nino(sesion: Session, nino_id: int) -> Nino | None:
    """Busca un niño por identificador."""
    return sesion.get(Nino, nino_id)


def respuesta_nino(nino: Nino) -> NinoRespuesta:
    """Construye la respuesta pública de un niño persistido."""
    if nino.id is None:
        raise ValueError("No se puede responder con un niño sin identificador.")
    return NinoRespuesta(id=nino.id, alias=nino.alias, avatar=nino.avatar)


def listar_ninos(sesion: Session, codigo: str) -> list[NinoRespuesta] | None:
    """Lista los niños de la clase ordenados por identificador."""
    clase = sesion.exec(select(Clase).where(Clase.codigo == codigo)).first()
    if clase is None:
        return None

    ninos = sesion.exec(
        select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
    ).all()
    return [respuesta_nino(nino) for nino in ninos]


def ingresar_nino(sesion: Session, datos: IngresoDatos) -> NinoRespuesta | None:
    """Actualiza el avatar del niño si pertenece a la clase indicada."""
    clase = sesion.exec(
        select(Clase).where(Clase.codigo == datos.codigo)
    ).first()
    if clase is None:
        return None

    nino = sesion.get(Nino, datos.nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None

    nino.avatar = datos.avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return respuesta_nino(nino)
