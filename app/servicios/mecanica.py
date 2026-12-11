"""Reglas de la mecánica Memoria de parejas."""

from sqlmodel import Session, select

from app.modelos import Actividad, FalloPareja, Pregunta


def fallos_de(sesion: Session, nino_id: int, pregunta_id: int) -> int:
    """Devuelve los fallos acumulados de una pareja para un niño."""
    registro = sesion.exec(
        select(FalloPareja).where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.pregunta_id == pregunta_id,
        )
    ).first()
    return registro.fallos if registro is not None else 0


def registrar_fallo(sesion: Session, nino_id: int, pregunta_id: int) -> int:
    """Suma y devuelve un fallo para la pareja indicada."""
    registro = sesion.exec(
        select(FalloPareja).where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.pregunta_id == pregunta_id,
        )
    ).first()
    if registro is None:
        registro = FalloPareja(nino_id=nino_id, pregunta_id=pregunta_id, fallos=1)
        sesion.add(registro)
    else:
        registro.fallos += 1
    sesion.commit()
    return registro.fallos


def registrar_acierto_primer_intento(
    sesion: Session, nino_id: int, pregunta_id: int
) -> int:
    """Resta un fallo a la pareja sin dejar el contador por debajo de cero."""
    registro = sesion.exec(
        select(FalloPareja).where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.pregunta_id == pregunta_id,
        )
    ).first()
    if registro is None:
        return 0
    registro.fallos = max(0, registro.fallos - 1)
    sesion.commit()
    return registro.fallos


def seleccionar_parejas(sesion: Session, nino_id: int, actividad_id: int) -> list[int]:
    """Devuelve las parejas de una actividad y hasta tres repeticiones prioritarias."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return []

    preguntas = sesion.exec(
        select(Pregunta.id)
        .where(Pregunta.actividad_id == actividad_id)
        .order_by(Pregunta.id)
    ).all()
    fallidas = sesion.exec(
        select(FalloPareja.pregunta_id)
        .join(Pregunta, Pregunta.id == FalloPareja.pregunta_id)
        .where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.fallos > 0,
            Pregunta.actividad_id == actividad_id,
        )
        .order_by(FalloPareja.fallos.desc(), Pregunta.id)
        .limit(3)
    ).all()
    return [*preguntas, *fallidas]


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Punto de extensión al guardar un intento; la mecánica no altera sus fallos."""


def progreso(sesion: Session, nino_id: int) -> dict[str, dict[str, int]]:
    """Devuelve los fallos pendientes del niño indexados por id de pregunta."""
    registros = sesion.exec(
        select(FalloPareja).where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.fallos > 0,
        )
    ).all()
    return {"fallos": {str(registro.pregunta_id): registro.fallos for registro in registros}}
