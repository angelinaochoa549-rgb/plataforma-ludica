"""Contenido inicial de ejemplo para el curso de Matemáticas."""

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Docente, Nino, Pregunta
from app.servicios.docentes import crear_docente

ACTIVIDADES_INICIALES = [
    (
        "Sumas y restas en acción",
        "Resuelve sumas y restas y encuentra el número que falta.",
        [
            ("7 + 5", ["12", "10", "13"], "12"),
            ("14 + 8", ["22", "21", "24"], "22"),
            ("23 − 9", ["14", "13", "16"], "14"),
            ("30 − 17", ["13", "12", "15"], "13"),
            ("15 − ? = 9", ["6", "5", "7"], "6"),
        ],
    ),
    (
        "Multiplicar y repartir",
        "Practica multiplicaciones y divisiones en partes iguales.",
        [
            ("7 × 8", ["56", "54", "64"], "56"),
            ("6 × 4", ["24", "20", "28"], "24"),
            ("12 ÷ 3", ["4", "3", "6"], "4"),
            ("20 ÷ 4", ["5", "4", "6"], "5"),
            ("9 × 3", ["27", "24", "21"], "27"),
        ],
    ),
    (
        "Matemáticas en la tienda",
        "Resuelve situaciones de compras, grupos iguales y números que faltan.",
        [
            (
                "Un lápiz cuesta 4 monedas y un cuaderno cuesta 7. ¿Cuánto cuestan juntos?",
                ["11", "10", "12"],
                "11",
            ),
            ("20 − 11", ["9", "8", "10"], "9"),
            (
                "Hay 3 bolsas con 5 dulces en cada una. ¿Cuántos dulces hay en total?",
                ["15", "8", "10"],
                "15",
            ),
            ("40 ÷ 5", ["8", "9", "7"], "8"),
            ("18 + ? = 25", ["7", "6", "8"], "7"),
        ],
    ),
]


def cargar_datos_iniciales(sesion: Session) -> None:
    """Carga la clase y el contenido de ejemplo si aún no hay ninguna clase."""
    if sesion.exec(select(Clase)).first() is not None:
        return

    clase = Clase(nombre="Grupo de ejemplo", codigo="MAT001")
    sesion.add(clase)
    sesion.flush()

    sesion.add_all(
        [
            Nino(alias="Colibri", avatar="colibri", clase_id=clase.id),
            Nino(alias="Tortuga", avatar="tortuga", clase_id=clase.id),
            Nino(alias="Delfin", avatar="delfin", clase_id=clase.id),
        ]
    )

    for orden, (titulo, descripcion, preguntas) in enumerate(ACTIVIDADES_INICIALES, start=1):
        actividad = Actividad(titulo=titulo, descripcion=descripcion, orden=orden)
        sesion.add(actividad)
        sesion.flush()

        sesion.add_all(
            [
                Pregunta(
                    enunciado=enunciado,
                    opciones=opciones,
                    respuesta_correcta=respuesta_correcta,
                    actividad_id=actividad.id,
                )
                for enunciado, opciones, respuesta_correcta in preguntas
            ]
        )

    sesion.commit()


def cargar_docente_inicial(sesion: Session, contrasena: str) -> None:
    """Crea el docente inicial si no existe todavía ninguno."""
    if sesion.exec(select(Docente)).first() is not None:
        return
    crear_docente(sesion, "docente", contrasena)
