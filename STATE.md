## Estado actual
MVP completo, versión 1.0, del curso Matemáticas con la mecánica Memoria de parejas.

- Entrada del niño: código de la clase, alias y avatar, con sesión en cookie firmada.
- Pantalla de juego: preguntas sin la respuesta correcta, revisión de cada respuesta en el servidor y registro de intentos con la fecha de Colombia.
- Mecánica Memoria de parejas: tablero por actividad, contador de fallos por niño y repetición de hasta 3 parejas con fallos.
- Acceso del docente con usuario y contraseña guardada como hash, y gestión de actividades protegida.
- Reporte de progreso por niño con intentos, actividades completadas y tiempo de juego, con filtro por alias.
- README con las ocho secciones y versión 1.0.0 en app/proyecto.py.
- Publicado en https://plataforma-ludica-pyw7.onrender.com con el CI en verde.
- Todas las pruebas de tests/aceptacion pasan y Ruff no reporta problemas.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-11 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-11 | La lógica de la API va en app/servicios/ y las rutas solo reciben y responden | Probar cada parte por separado |
| 2026-11-11 | La carga inicial solo se ejecuta si no hay ninguna clase | Render borra el disco en cada despliegue y reiniciar no debe duplicar datos |
| 2026-12-14 | La revisión de cada respuesta la hace el servidor | El navegador está en manos del usuario y no debe recibir la respuesta correcta antes de tiempo |
| 2026-12-14 | La sesión va en una cookie firmada con SECRET_KEY | Si el contenido cambia, la firma deja de coincidir y el servidor descarta la sesión |
| 2026-12-14 | La contraseña del docente se guarda como hash PBKDF2-SHA256 y se lee de DOCENTE_CONTRASENA | No guardar contraseñas en claro ni en el código |
| 2026-12-14 | La regla de la mecánica va aislada en app/servicios/mecanica.py | Modificarla y probarla sin afectar el resto del sistema |
| 2026-12-14 | Las fechas se guardan en hora de Colombia con sa_column=Column(DateTime) | Render usa UTC y SQLModel rechaza fechas sin zona horaria en otras columnas |

## Siguiente paso
Hacer una de las actividades extra: mostrar el estado de la mecánica en el reporte del docente, o exportar el reporte a CSV.