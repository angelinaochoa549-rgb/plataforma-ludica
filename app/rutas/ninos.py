"""Endpoints de la API para la entrada y sesión de los niños."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import ninos as servicio

router = APIRouter(tags=["Niños"])


@router.get(
    "/api/clases/{codigo}/ninos",
    response_model=list[servicio.NinoRespuesta],
)
def listar_ninos(codigo: str, sesion: SesionDep) -> list[servicio.NinoRespuesta]:
    """Lista por identificador los niños de una clase."""
    ninos = servicio.listar_ninos(sesion, codigo)
    if ninos is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return ninos


@router.post("/api/ingreso", response_model=servicio.NinoRespuesta)
def ingresar_nino(
    datos: servicio.IngresoDatos,
    request: Request,
    sesion: SesionDep,
) -> servicio.NinoRespuesta:
    """Guarda el avatar elegido y abre la sesión del niño."""
    nino = servicio.ingresar_nino(sesion, datos)
    if nino is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    request.session["nino_id"] = nino.id
    return nino


@router.get("/api/yo", response_model=servicio.NinoRespuesta)
def obtener_nino_actual(
    nino: Annotated[Nino, Depends(nino_actual)],
) -> servicio.NinoRespuesta:
    """Devuelve los datos del niño guardado en la sesión."""
    return servicio.respuesta_nino(nino)


@router.post("/api/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    """Cierra la sesión del niño."""
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
