# Plataforma lúdica de cursos para niños

## Descripción

Plataforma web educativa para que niños de primaria practiquen el curso de **Matemáticas** mediante la mecánica **Memoria de parejas**. Está dirigida a niños que juegan con un alias y un avatar, y a docentes que gestionan actividades y consultan el progreso de cada niño.

## Funcionalidades

- **H1. Gestión de actividades:** el docente crea actividades con al menos cinco preguntas, cada una con enunciado, entre tres y cuatro opciones y una respuesta correcta.
- **H2. Contenido inicial:** cuando la base de datos está vacía, se cargan una clase de ejemplo, tres actividades de cinco preguntas y tres niños ficticios.
- **H3. Acceso del niño:** el niño ingresa con el código de su clase, selecciona su alias y elige uno de seis avatares, sin utilizar correo electrónico.
- **H4. Resolución de preguntas:** se informa de inmediato si la respuesta es correcta y, al completar la actividad, se registran los aciertos, el total de preguntas, la duración en segundos y la fecha.
- **H5. Memoria de parejas:** cada actividad presenta parejas de enunciado y respuesta; la siguiente partida repite hasta tres parejas falladas, priorizando las de más fallos y, en caso de empate, las creadas primero.
- **H6. Progreso:** el docente consulta por niño el tiempo total de juego, las actividades completadas sin duplicados y el porcentaje de aciertos.

## Requisitos

- Python 3.11 o superior.
- Dependencias de aplicación y desarrollo declaradas en `requirements.txt` y `requirements-dev.txt`.
- SQLite se utiliza de forma predeterminada en el entorno local.

## Ejecución local

Los siguientes comandos se ejecutan en PowerShell desde la carpeta del proyecto.

Crear el entorno virtual:

```powershell
python -m venv .venv
```

Activarlo:

```powershell
.venv\Scripts\Activate.ps1
```

Instalar las dependencias de desarrollo:

```powershell
python -m pip install -r requirements-dev.txt
```

Definir las variables de entorno para esta sesión de PowerShell. Los valores entre corchetes son ejemplos para desarrollo; se deben reemplazar por valores propios:

```powershell
$env:SECRET_KEY = "[clave de desarrollo]"
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
```

Iniciar el servidor:

```powershell
python -m uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000` y la documentación de la API en `http://127.0.0.1:8000/docs`.

## Pruebas

Ejecutar las pruebas automatizadas:

```powershell
python -m pytest -v
```

Revisar el estilo con Ruff:

```powershell
ruff check .
```

## Despliegue

El despliegue está configurado para Render mediante `render.yaml`. Se debe conectar el repositorio en Render y utilizar la configuración declarada en ese archivo. En la configuración de variables de entorno del servicio, se debe definir `DOCENTE_CONTRASENA`; `SECRET_KEY` se genera mediante la configuración de Render.

GitHub Actions ejecuta el CI en las solicitudes de integración y al actualizar la rama `main`. Comprueba Ruff, ejecuta las pruebas con pytest y verifica que la aplicación responda en `/salud`. El despliegue automático de Render está configurado para proceder cuando pasan las comprobaciones.

## Dirección pública

La dirección pública definida en `URL_PUBLICA` de `app/proyecto.py` es: <https://plataforma-ludica-pyw7.onrender.com>.

## Limitaciones conocidas

- En Render, la base de datos utiliza SQLite en un disco temporal. En el plan gratuito, ese disco se borra con cada despliegue y cuando el servicio vuelve a activarse después de una suspensión por inactividad. Al borrarse la base de datos, se pierden los intentos registrados; al iniciar, se vuelve a crear el contenido inicial y, si `DOCENTE_CONTRASENA` está configurada, el usuario docente inicial.
- `GET /api/actividades` es público y muestra las respuestas correctas. Además, el navegador envía los aciertos de cada intento; por ello, estos valores no se validan de forma independiente en el servidor.
