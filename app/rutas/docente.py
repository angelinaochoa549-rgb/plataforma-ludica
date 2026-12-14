"""Rutas de ingreso, salida y página de acceso del docente."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.rutas.dependencias import SesionDep
from app.servicios import docentes as servicio_docentes

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(tags=["Docente"])


class CredencialesDocente(BaseModel):
    usuario: str
    contrasena: str


class DocenteRespuesta(BaseModel):
    usuario: str


@router.post(
    "/api/docente/ingreso",
    response_model=DocenteRespuesta,
)
def ingreso_api(
    datos: CredencialesDocente,
    request: Request,
    sesion: SesionDep,
) -> DocenteRespuesta:
    """Autentica al docente e inicia su sesión."""
    docente = servicio_docentes.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None or docente.id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session.clear()
    request.session["docente_id"] = docente.id
    return DocenteRespuesta(usuario=docente.usuario)


@router.post("/api/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salida_api(request: Request) -> Response:
    """Cierra la sesión del docente."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/docente/ingreso",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def pagina_ingreso(request: Request) -> HTMLResponse:
    """Muestra el formulario de ingreso del docente."""
    return _pagina_ingreso(request)


@router.post("/docente/ingreso", include_in_schema=False)
def enviar_ingreso(
    request: Request,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
    sesion: SesionDep,
) -> Response:
    """Autentica el formulario y muestra un aviso cuando falla."""
    docente = servicio_docentes.autenticar(sesion, usuario, contrasena)
    if docente is None or docente.id is None:
        return _pagina_ingreso(
            request,
            aviso="El usuario o la contraseña no son correctos.",
        )
    request.session.clear()
    request.session["docente_id"] = docente.id
    return RedirectResponse(
        url="/docente/reporte",
        status_code=status.HTTP_303_SEE_OTHER,
    )


def _pagina_ingreso(request: Request, aviso: str | None = None) -> HTMLResponse:
    return plantillas.TemplateResponse(
        request,
        "docente_ingreso.html",
        {"aviso": aviso},
    )
