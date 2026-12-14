"""Reglas de negocio para crear y autenticar docentes."""

from sqlmodel import Session, select

from app.modelos import Docente
from app.servicios.seguridad import generar_hash, verificar_contrasena


def crear_docente(sesion: Session, usuario: str, contrasena: str) -> Docente:
    """Guarda un docente usando un hash de su contraseña."""
    docente = Docente(usuario=usuario, hash_contrasena=generar_hash(contrasena))
    sesion.add(docente)
    sesion.commit()
    sesion.refresh(docente)
    return docente


def autenticar(
    sesion: Session, usuario: str, contrasena: str
) -> Docente | None:
    """Devuelve el docente si sus credenciales son válidas."""
    docente = sesion.exec(
        select(Docente).where(Docente.usuario == usuario)
    ).first()
    if docente is None or not verificar_contrasena(
        contrasena, docente.hash_contrasena
    ):
        return None
    return docente


def obtener_docente(sesion: Session, docente_id: int) -> Docente | None:
    """Busca un docente por identificador."""
    return sesion.get(Docente, docente_id)
