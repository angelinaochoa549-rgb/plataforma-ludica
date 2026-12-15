# AGENTS.md

Contexto del proyecto para los agentes de IA. Léalo antes de cualquier cambio.

## Proyecto

Plataforma web lúdica de cursos para niños. Curso: Matemáticas. Mecánica: Memoria de parejas.
Roles: docente y niño. El niño entra con código de clase y avatar, sin correo.

## Stack

- Python 3.11 o superior, FastAPI, plantillas Jinja2
- SQLModel con SQLite en desarrollo y PostgreSQL al publicar
- pytest con TestClient, Ruff
- GitHub Actions para el CI y Render para el despliegue

## Comandos

- Instalar: `pip install -r requirements-dev.txt`
- Hook de pre-commit: `pre-commit install`
- Ejecutar: `uvicorn app.main:app --reload`
- Pruebas: `pytest -v`
- Estilo: `ruff check .`
- Entrega semanal: `python entregar.py N` (N = número de semana)

## Estructura

- `app/main.py`: punto de entrada FastAPI
- `app/proyecto.py`: datos del proyecto (APRENDIZ, CURSO, MECANICA, VERSION, URL_PUBLICA)
- `app/rutas/`: api.py (/salud, /api/proyecto) y paginas.py (/, /sw.js); reciben la petición y llaman a los servicios, sin regla de negocio
- `app/servicios/`: regla de negocio, con pruebas propias
- `app/modelos/`: tablas de SQLModel
- `app/templates/`: vistas Jinja2
- `app/static/`: interfaz y PWA (manifest, sw.js, iconos)
- `tests/`: pruebas; `tests/aceptacion/`: criterios de la especificación
- `entregar.py`: genera el PDF de la entrega semanal

## Convenciones

- Nombres en español, claros y completos.
- Cambios pequeños, una tarea por rama y prueba antes del código.
- Al iniciar cada sesión, leer STATE.md.

## Qué no hacer

- No escribir claves ni contraseñas en el código: se leen de variables de entorno.
- No instalar dependencias sin verificar que existen en pypi.org.
- No modificar ni borrar pruebas para que pasen.
- No usar datos personales reales.
- No hacer commit ni push: los hace el desarrollador.

## Lecciones aprendidas

Cada vez que el agente se equivoque, escriba aquí la regla que evita repetir el error.

«Al generar contenido para Memoria de parejas, las respuestas correctas deben ser todas distintas entre sí, porque cada respuesta es una carta del tablero.»
«Los enunciados de las cartas deben ser cortos, como 12 ÷ 3, y no problemas con texto largo.»
«Las dependencias de FastAPI se declaran con Annotated[Session, Depends(obtener_sesion)], porque Ruff rechaza Depends como valor por defecto (B008)».
«Las dependencias de rutas deben delegar las consultas de negocio al servicio correspondiente; no deben acceder directamente a la base de datos fuera de esa capa».
«En los esquemas de respuesta, los campos de fecha se tipan como datetime, no como object, para conservar el tipo concreto y la validación correcta».
«En rutas FastAPI que alternan entre HTML y redirección, se tipa el retorno como Response para evitar un response_model inválido de la unión».
- Antes de cualquier commit se verifica la rama con `git branch --show-current`, y cada actividad se hace en su propia rama creada antes de editar archivos.
- Los comandos de Git que cambian el historial (`reset --hard`, `clean`) no se ejecutan sin revisar antes `git log --oneline origin/main..HEAD`, porque pueden descartar trabajo que aún no está en GitHub.
- Las contraseñas y claves se entregan por variables de entorno y nunca se escriben en el código, en los prompts ni en las capturas.
- Los archivos de pruebas de aceptación no se modifican: si una prueba falla, se corrige el código.