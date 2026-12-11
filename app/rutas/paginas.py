"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import juego as servicio_juego
from app.servicios import ninos as servicio_ninos

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrada(request: Request):
    """Muestra el formulario para escribir el código de clase."""
    return _pagina_entrada(request)


@router.post("/entrar")
def enviar_codigo(codigo: Annotated[str, Form()]) -> RedirectResponse:
    """Normaliza el código y lleva a la selección de niño."""
    codigo_normalizado = codigo.strip().upper()
    if not codigo_normalizado:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Escribe el código de tu clase.",
        )
    return RedirectResponse(
        url=f"/entrar/{codigo_normalizado}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def elegir_nino(
    request: Request,
    codigo: str,
    sesion: SesionDep,
):
    """Muestra los alias y avatares disponibles para una clase."""
    ninos = servicio_ninos.listar_ninos(sesion, codigo)
    if ninos is None:
        return _pagina_entrada(
            request,
            aviso="No encontramos esa clase. Revisa el código e inténtalo de nuevo.",
            codigo=codigo,
        )

    avatares = [
        {"valor": valor, "nombre": nombre}
        for valor, nombre in (
            ("colibri", "Colibrí"),
            ("tortuga", "Tortuga"),
            ("delfin", "Delfín"),
            ("jaguar", "Jaguar"),
            ("buho", "Búho"),
            ("rana", "Rana"),
        )
    ]
    return plantillas.TemplateResponse(
        request,
        "elegir_nino.html",
        {"codigo": codigo, "ninos": ninos, "avatares": avatares},
    )


@router.post("/entrar/{codigo}")
def enviar_eleccion(
    request: Request,
    codigo: str,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[servicio_ninos.Avatar, Form()],
    sesion: SesionDep,
) -> RedirectResponse:
    """Guarda el avatar, inicia la sesión y abre el juego."""
    datos = servicio_ninos.IngresoDatos(
        codigo=codigo,
        nino_id=nino_id,
        avatar=avatar,
    )
    nino = servicio_ninos.ingresar_nino(sesion, datos)
    if nino is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    """Muestra el saludo y las actividades disponibles para el niño."""
    nino = _nino_de_pagina(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {
            "nino": nino,
            "actividades": servicio_juego.listar_actividades(sesion),
        },
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar(request: Request, actividad_id: int, sesion: SesionDep):
    """Muestra la pantalla de una actividad para el niño."""
    nino = _nino_de_pagina(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividad = servicio_juego.obtener_actividad_juego(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {"nino": nino, "actividad": actividad},
    )


@router.post("/salir")
def salir(request: Request) -> RedirectResponse:
    """Cierra la sesión del niño y vuelve a la entrada."""
    request.session.clear()
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


def _pagina_entrada(
    request: Request,
    aviso: str | None = None,
    codigo: str = "",
) -> HTMLResponse:
    return plantillas.TemplateResponse(
        request,
        "entrar.html",
        {"aviso": aviso, "codigo": codigo},
    )


def _nino_de_pagina(request: Request, sesion: SesionDep) -> Nino | None:
    try:
        return nino_actual(request, sesion)
    except HTTPException as error:
        if error.status_code != status.HTTP_401_UNAUTHORIZED:
            raise
        return None


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
