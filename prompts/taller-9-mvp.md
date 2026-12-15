Taller 9: producto mínimo viable

Curso: Matemáticas. Mecánica: Memoria de parejas.

Entrada del niño

Objetivo: Implementar la entrada del niño con código de clase, alias, avatar y sesión con cookie firmada.
Herramienta y modelo: Copilot con el modelo Auto(selección automática de Copilot).
Prompt:

## Rol
Actúa como desarrollador web con experiencia en FastAPI, Jinja2 y sesiones de Starlette.

## Objetivo
Implementar la entrada del niño: el niño escribe el código de la clase, elige su alias en la lista de niños de esa clase y elige uno de los 6 avatares; la aplicación guarda el avatar y abre una sesión.

## Contexto
Lee AGENTS.md, specs/spec.md, specs/respuestas-cliente.md, app/main.py, app/modelos/__init__.py, app/rutas/paginas.py, app/templates/base.html, app/static/estilos.css, tests/aceptacion/conftest.py y tests/aceptacion/test_ingreso_nino.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.

Contrato:
- La sesión se maneja con SessionMiddleware de Starlette, registrado en app/main.py con secret_key igual a os.getenv("SECRET_KEY") o, si la variable no existe, una clave temporal generada con secrets.token_urlsafe(32).
- GET /api/clases/{codigo}/ninos: 200 con [{"id", "alias", "avatar"}] de los niños de la clase, ordenados por id, o 404 si el código no existe.
- POST /api/ingreso con {"codigo", "nino_id", "avatar"}: guarda el avatar del niño, guarda nino_id en request.session y responde 200 con {"id", "alias", "avatar"}. Responde 422 si el avatar no es colibri, tortuga, delfin, jaguar, buho o rana, y 404 si la clase no existe o el niño no pertenece a ella.
- GET /api/yo: 200 con {"id", "alias", "avatar"} del niño de la sesión, o 401 sin sesión.
- POST /api/salida: 204 y borra nino_id de la sesión.
- GET /entrar: página con un formulario que pide el código en un campo name="codigo" y lleva a /entrar/{codigo}, con el código convertido a mayúsculas.
- GET /entrar/{codigo}: página con los alias de la clase como opciones y los 6 avatares como imágenes /static/avatares/{avatar}.svg. Al enviarla, POST /entrar/{codigo} guarda el avatar, abre la sesión y redirige con 303 a /juego. Si el código no existe, se muestra de nuevo el formulario de /entrar con un aviso.

## Restricciones
- La función nino_actual, que lee la sesión y responde 401 si no hay niño, va en un archivo nuevo app/rutas/dependencias.py, junto con la dependencia de la sesión de base de datos SesionDep = Annotated[Session, Depends(obtener_sesion)], con obtener_sesion importada de app.db, porque las pruebas reemplazan esa función. Ambas dependencias se usan con Annotated.
- La lógica va en app/servicios/ninos.py; las rutas de la API van en app/rutas/ninos.py con tags=["Niños"]; las páginas van en app/rutas/paginas.py y sus plantillas en app/templates, extendiendo base.html y usando las clases de estilos.css.
- Las páginas obtienen la sesión de base de datos con la misma dependencia de la API, para que las pruebas usen su base de datos en memoria.
- Los campos de formulario se reciben con Annotated, por ejemplo Annotated[int, Form()] o Annotated[str, Form()], que es la forma recomendada por FastAPI y evita el aviso B008 de Ruff.
- No modifiques ningún archivo de la carpeta tests ni requirements.txt.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Con la clase de la carga inicial, cuyo código es MAT001, POST /api/ingreso con {"codigo": "MAT001", "nino_id": 1, "avatar": "jaguar"} responde 200 con {"id": 1, "alias": "Calibrí", "avatar": "jaguar"}, y después GET /api/yo responde lo mismo.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_ingreso_nino.py, y ruff check . no reporta errores. Si después de 3 intentos no se cumple, detente y explica el problema.

Resultado: Necesitó dos rondas de corrección y tres pasadas de validación. La primera validación falló porque faltaba python-multipart en el entorno, aunque estaba declarado en requirements.txt, y Ruff detectó un orden incorrecto de imports; se instaló el paquete y se corrigieron los imports, y las pruebas y Ruff pasaron. Antes de cerrar, se ajustó nino_actual para que delegara la consulta al servicio y las verificaciones volvieron a pasar. El error de diseño fue consultar la base de datos directamente desde la dependencia de ruta, en vez de delegar esa operación a app/servicios/. Ya se corrigió y la regla quedó registrada en AGENTS.md.

Pantalla de juego

Objetivo: Implementar la pantalla de juego con revisión de respuestas en el servidor y registro de intentos.
Herramienta y modelo: Copilot con el modelo Auto(selección automática de Copilot).
Prompt:

## Rol
Actúa como desarrollador web con experiencia en FastAPI, SQLModel, Jinja2 y JavaScript.

## Objetivo
Implementar la pantalla de juego: el niño ve las actividades, responde las preguntas de una actividad, sabe de inmediato si acertó y, al terminar, se registra su intento.

## Contexto
Lee AGENTS.md, specs/spec.md, specs/respuestas-cliente.md, app/modelos/__init__.py, app/rutas/dependencias.py, app/rutas/paginas.py, app/servicios/actividades.py, app/templates/base.html, app/static/estilos.css, tests/aceptacion/conftest.py y tests/aceptacion/test_juego.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.

Contrato:
- Todas las rutas de este contrato requieren un niño en la sesión: sin él, la API responde 401 y las páginas redirigen con 303 a /entrar.
- GET /api/actividades/{id}/jugar: 200 con {"id", "titulo", "descripcion", "preguntas": [{"id", "enunciado", "opciones"}]}, sin la respuesta correcta en ninguna parte, o 404 si la actividad no existe.
- POST /api/actividades/{id}/respuestas con {"pregunta_id", "respuesta"}: 200 con {"correcta", "respuesta_correcta"}, o 404 si la pregunta no pertenece a la actividad.
- POST /api/intentos con {"actividad_id", "aciertos", "total", "duracion_segundos"}: guarda el intento del niño de la sesión y responde 201 con {"id", "actividad_id", "aciertos", "total", "porcentaje", "fecha"}. Responde 422 si aciertos es negativo o mayor que total, si total es menor que 1 o si duracion_segundos es negativa, y 404 si la actividad no existe.
- GET /juego: página que saluda al niño por su alias, muestra su avatar, lista las actividades en orden con un enlace a /juego/{id} y tiene un botón Salir que envía POST /salir, que cierra la sesión y redirige con 303 a /entrar.
- GET /juego/{id}: página de la actividad que carga app/static/juego.js. El script pide las preguntas a /jugar, muestra una pregunta a la vez con un botón por opción, envía cada respuesta a /respuestas, muestra «¡Muy bien!» o la respuesta correcta y, al terminar, envía el intento con la duración en segundos y muestra los aciertos.

## Restricciones
- La revisión de cada respuesta la hace el servidor: juego.js nunca recibe la respuesta correcta antes de que el niño responda.
- La lógica va en app/servicios/juego.py y las rutas de la API en app/rutas/juego.py, con tags=["Juego"] y el niño recibido con la dependencia nino_actual.
- La fecha del intento se guarda en hora de Colombia, sin zona horaria, con una función ahora_colombia() de un archivo nuevo app/servicios/fechas.py que usa timezone(timedelta(hours=-5)). En el modelo Intento, el campo fecha se declara con sa_column=Column(DateTime), porque las versiones recientes de SQLModel rechazan las fechas sin zona horaria en una columna declarada de otra forma.
- Las validaciones del intento se declaran en un esquema de Pydantic, para que FastAPI responda 422.
- Las plantillas de las páginas se llaman app/templates/juego.html y app/templates/jugar.html.
- No modifiques ningún archivo de la carpeta tests ni requirements.txt.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Toma la primera pregunta de la primera actividad de app/datos_iniciales.py. Si su respuesta correcta es X y el niño envía otra opción, POST /api/actividades/1/respuestas con {"pregunta_id": <id de esa pregunta>, "respuesta": "<una opción incorrecta de esa pregunta>"} responde {"correcta": false, "respuesta_correcta": "X"}. Usa esos valores reales en la prueba manual y en el plan.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_juego.py, y ruff check . no reporta errores. Si después de 3 intentos no se cumple, detente y explica el problema.

Resultado: Copilot necesitó una ronda de implementación. La ejecución inicial de las pruebas, antes de implementar la pantalla, falló porque todavía no existían las rutas ni el flujo de juego; después de implementarlos, las 15 pruebas de aceptación del juego pasaron, y la suite completa pasó con 46 pruebas. Ruff también pasó sin errores.

Antes de validar, se corrigió el tipo de fecha en el esquema de respuesta de object a datetime. La regla que evita repetir ese error quedó registrada en AGENTS.md: los campos de fecha deben conservar su tipo concreto datetime, no declararse como object. No hubo fallos de pruebas ni de Ruff que exigieran una segunda ronda de correcciones.

La lección previa relevante de la entrada del niño, también registrada en AGENTS.md, es que las dependencias de rutas deben delegar las consultas de negocio al servicio correspondiente y no consultar la base de datos directamente.

Regla de la mecánica

Objetivo: Implementar la mecánica Memoria de parejas con fallos por niño y repetición de las parejas más difíciles.
Herramienta y modelo: Copilot con el modelo Auto(selección automática de Copilot).
Prompt:

## Rol
Actúa como desarrollador web con experiencia en FastAPI, SQLModel, Jinja2 y JavaScript.

## Objetivo
Implementar la mecánica Memoria de parejas: el tablero contiene las parejas de una actividad, registra los fallos de cada niño y repite hasta tres parejas falladas en partidas posteriores.

## Contexto
Lee AGENTS.md, STATE.md, specs/spec.md, specs/respuestas-cliente.md, specs/contrato-memoria.md, app/modelos/__init__.py, app/rutas/dependencias.py, app/rutas/paginas.py, app/rutas/juego.py, app/servicios/juego.py, app/static/juego.js y tests/aceptacion/test_mecanica_memoria.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.

Contrato:
- Cada pregunta es una pareja: su enunciado y su respuesta correcta son las dos cartas.
- Cada niño tiene un contador de fallos por pareja. Fallar al descubrir una pareja suma 1 a cada pareja involucrada y acertar al primer intento resta 1 al contador de esa pareja, sin bajar de 0.
- Cada actividad es un tablero con todas sus preguntas en orden de id. Después se repiten hasta 3 preguntas de esa actividad que tengan fallos mayores que 0, ordenadas de más fallos a menos y, en empate, por id.
- Una pareja sin fallos no se repite.
- El modelo FalloPareja tiene id, nino_id, pregunta_id y fallos, con fallos=0 por defecto y un solo registro por niño y pregunta.
- Implementa en app/servicios/mecanica.py las funciones fallos_de(sesion, nino_id, pregunta_id), registrar_fallo(sesion, nino_id, pregunta_id), registrar_acierto_primer_intento(sesion, nino_id, pregunta_id), seleccionar_parejas(sesion, nino_id, actividad_id), al_registrar_intento(sesion, nino_id) y progreso(sesion, nino_id).
- fallos_de devuelve 0 si no existe un registro. registrar_fallo suma 1 y registrar_acierto_primer_intento resta 1 sin bajar de 0.
- seleccionar_parejas devuelve primero todos los id de las preguntas de la actividad, ordenados por id, y luego repite como máximo 3 preguntas falladas según el orden indicado.
- progreso devuelve {"fallos": {"<pregunta_id>": fallos}} solo para las parejas del niño con fallos mayores que 0.
- GET /api/progreso responde el resultado de progreso y 401 sin sesión.
- POST /api/memoria/resultado recibe {"pregunta_id": 7, "primer_intento": false}; si primer_intento es false registra un fallo y si es true registra un acierto al primer intento. Responde 200 con {"pregunta_id": 7, "fallos": 1}, 401 sin sesión y 404 si la pregunta no existe.
- GET /api/actividades/{id}/tablero responde 200 con {"parejas": [{"pregunta_id": 7, "enunciado": "...", "respuesta": "..."}]} en el orden de seleccionar_parejas, 401 sin sesión y 404 si la actividad no existe.
- En /juego/{id}, el tablero muestra boca abajo dos cartas por cada elemento de parejas: una con el enunciado y otra con la respuesta, mezcladas al azar.
- Al descubrir todas las parejas se registra el intento con POST /api/intentos: aciertos es el número de parejas descubiertas al primer intento y total es el número de parejas del tablero.

## Restricciones
- Las reglas de negocio van en app/servicios/mecanica.py; las rutas no deben consultar directamente la base de datos fuera de la capa de servicios.
- Las rutas reciben el niño con nino_actual y la sesión de base de datos con SesionDep, ambas con Annotated.
- El modelo FalloPareja usa SQLModel y una clave única compuesta por nino_id y pregunta_id.
- juego.js nunca recibe información privilegiada antes de que la jugada termine: el endpoint /resultado recibe el resultado de la jugada y actualiza los contadores en el servidor.
- Si al voltear dos cartas no forman pareja, juego.js envía un fallo para cada una de las dos preguntas involucradas.
- Cuando se descubre una pareja que no haya fallado en esa partida, juego.js envía un acierto al primer intento.
- No modifiques ningún archivo de la carpeta tests ni requirements.txt.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Si una pareja tiene 2 fallos y otra tiene 1, en la siguiente partida de la misma actividad se repiten primero las dos copias de la pareja con 2 fallos y después las del orden correspondiente entre las parejas empatadas. Las parejas que lleguen a 0 fallos dejan de repetirse.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_mecanica_memoria.py, y ruff check . no reporta errores. Si después de 3 intentos no se cumple, detente y explica el problema.

Resultado: Se implementó la mecánica Memoria de parejas en app/servicios/mecanica.py, con el modelo FalloPareja, los endpoints /api/progreso, /api/memoria/resultado y /api/actividades/{id}/tablero, y el tablero en /juego/{id}. Las pruebas de tests/aceptacion/test_mecanica_memoria.py pasaron junto con el resto de la suite, y Ruff no reportó errores. No se modificaron las pruebas.

Acceso del docente

Objetivo: Implementar el acceso del docente con usuario y contraseña, y proteger la gestión de actividades para que solo el docente pueda crear, modificar o eliminar actividades.
Herramienta y modelo: Copilot con el modelo Auto(selección automática de Copilot).
Prompt:

## Rol
Actúa como desarrollador backend con experiencia en FastAPI y en seguridad de aplicaciones web.

## Objetivo
Implementar el acceso del docente con usuario y contraseña, y proteger la gestión de actividades para que solo el docente pueda crear, modificar o eliminar actividades.

## Contexto
Lee AGENTS.md, specs/spec.md, app/modelos/__init__.py, app/rutas/dependencias.py, app/rutas/actividades.py, app/rutas/paginas.py, app/datos_iniciales.py, app/main.py, .env.example, tests/aceptacion/conftest.py, tests/aceptacion/test_docente.py y tests/aceptacion/test_actividades.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.

Contrato:
- Modelo Docente en app/modelos/__init__.py con id, usuario, que es único, y hash_contrasena.
- app/servicios/seguridad.py: generar_hash(contrasena) -> str y verificar_contrasena(contrasena, hash_guardado) -> bool, con hashlib.pbkdf2_hmac y SHA-256, 600 000 iteraciones y una sal aleatoria de 16 bytes por contraseña, guardados en el formato pbkdf2_sha256$iteraciones$sal$hash. La comparación usa hmac.compare_digest.
- app/servicios/docentes.py: crear_docente(sesion, usuario, contrasena) -> Docente y autenticar(sesion, usuario, contrasena) -> Docente | None.
- POST /api/docente/ingreso con {"usuario", "contrasena"}: guarda docente_id en la sesión y responde 200 con {"usuario"}, o 401 si los datos no son correctos.
- POST /api/docente/salida: 204 y borra docente_id de la sesión.
- POST, PUT y DELETE de /api/actividades responden 401 sin docente en la sesión. GET sigue siendo público.
- GET /docente/ingreso: página con un formulario con los campos name="usuario" y name="contrasena". Si los datos son correctos, POST /docente/ingreso redirige con 303 a /docente/reporte; si no, muestra de nuevo el formulario con un aviso.
- Al iniciar la aplicación, si existe la variable de entorno DOCENTE_CONTRASENA y no hay ningún docente, se crea el docente con usuario docente y esa contraseña.

## Restricciones
- La contraseña nunca se guarda, nunca se muestra en la terminal y nunca se escribe en el código: solo se guarda su hash.
- La función docente_actual, que responde 401 sin docente en la sesión, va en app/rutas/dependencias.py y se usa con Annotated.
- Las rutas del docente van en app/rutas/docente.py con tags=["Docente"].
- La creación del docente inicial va en app/datos_iniciales.py y se llama desde el ciclo de vida de app/main.py, aunque la base de datos ya tenga datos.
- En .env.example se agrega la línea DOCENTE_CONTRASENA= sin valor, con un comentario que explique para qué sirve.
- No uses bibliotecas externas para el hash. No modifiques ningún archivo de la carpeta tests ni requirements.txt.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Sin ingreso, POST /api/actividades responde 401. Después de POST /api/docente/ingreso con {"usuario": "docente", "contrasena": "clave-de-prueba-123"}, la misma petición responde 201.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_docente.py y tests/aceptacion/test_actividades.py, y ruff check . no reporta errores. Si después de 3 intentos no se cumple, detente y explica el problema.

Resultado: Se añadió el modelo Docente, el hash de contraseñas PBKDF2-SHA256 con 600 000 iteraciones y sal aleatoria, la autenticación de la API y del formulario, y la protección de las operaciones de escritura de actividades. La carga inicial del docente queda condicionada a DOCENTE_CONTRASENA y a que todavía no exista un docente. La primera ejecución de pytest falló al declarar el retorno HTML o redirección como una unión de tipos; se cambió a Response. La validación final pasó con 65 pruebas en python -m pytest -v y Ruff limpio con ruff check . No se modificaron las pruebas.

Reporte de progreso

Objetivo: Implementar el reporte de progreso para el docente: por cada niño, cuántos intentos hizo, cuántas actividades distintas completó y cuánto tiempo jugó, con un filtro por alias.
Herramienta y modelo: Copilot con el modelo Auto(selección automática de Copilot).
Prompt:

## Rol
Actúa como desarrollador web con experiencia en FastAPI, SQLModel y Jinja2.

## Objetivo
Implementar el reporte de progreso para el docente: por cada niño, cuántos intentos hizo, cuántas actividades distintas completó y cuánto tiempo jugó, con un filtro por alias.

## Contexto
Lee AGENTS.md, specs/spec.md, specs/respuestas-cliente.md, app/modelos/__init__.py, app/rutas/dependencias.py, app/rutas/docente.py, app/rutas/paginas.py, app/templates/base.html, app/static/estilos.css, tests/aceptacion/conftest.py y tests/aceptacion/test_reporte.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.

Contrato:
- GET /api/reporte: 200 con una fila por niño, ordenada por alias, con {"nino_id", "alias", "avatar", "intentos", "actividades_completadas", "tiempo_juego_segundos"}. actividades_completadas cuenta las actividades distintas en las que el niño tiene al menos un intento; tiempo_juego_segundos es la suma de duracion_segundos de sus intentos. Responde 401 sin docente en la sesión.
- El parámetro opcional alias filtra los niños cuyo alias contiene ese texto, sin distinguir mayúsculas de minúsculas.
- GET /docente/reporte: página con una tabla con el avatar, el alias, los intentos, las actividades completadas y el tiempo de juego en minutos con un decimal; un formulario de búsqueda por alias que usa el mismo filtro, y un botón Salir que envía POST /docente/salir, que cierra la sesión del docente y redirige con 303 a /docente/ingreso. Sin docente en la sesión, la página redirige con 303 a /docente/ingreso.

## Restricciones
- La consulta va en app/servicios/reporte.py; la ruta GET /api/reporte va en app/rutas/docente.py y recibe el docente con la dependencia docente_actual.
- La página usa la plantilla app/templates/reporte.html, que extiende base.html y reutiliza las clases de estilos.css.
- No modifiques ningún archivo de la carpeta tests ni requirements.txt.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Toma el primer niño de la carga inicial de app/datos_iniciales.py. Si ese niño hizo 3 intentos, de 60, 40 y 50 segundos, en 2 actividades distintas, su fila incluye {"intentos": 3, "actividades_completadas": 2, "tiempo_juego_segundos": 150} y la página muestra 2.5 minutos. GET /api/reporte?alias=<las primeras letras del alias de otro niño, en minúsculas> devuelve solo la fila de ese niño.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_reporte.py, y ruff check . no reporta errores. Si después de 3 intentos no se cumple, detente y explica el problema.

Resultado: Se implementó el servicio de reporte en app/servicios/reporte.py, la API protegida y las rutas de página y salida en app/rutas/docente.py, y la plantilla app/templates/reporte.html extendiendo base.html. La tabla muestra avatar, alias, intentos, actividades completadas y tiempo en minutos con un decimal; el filtro por alias funciona sin distinguir mayúsculas y la salida redirige al ingreso del docente con 303. La validación final pasó con 70 pruebas en python -m pytest -v y ruff check . sin errores.

Versión 1.0

Objetivo: Reescribir README.md para la versión 1.0 de la plataforma lúdica, de modo que otra persona pueda entender el producto, ejecutarlo en su equipo y publicarlo.
Herramienta y modelo: Copilot con el modelo Auto(selección automática de Copilot).
Prompt:

## Rol
Actúa como redactor técnico con experiencia en la documentación de proyectos de software.

## Objetivo
Reescribir README.md para la versión 1.0 de la plataforma lúdica, de modo que otra persona pueda entender el producto, ejecutarlo en su equipo y publicarlo.

## Contexto
Lee AGENTS.md, STATE.md, specs/spec.md, specs/respuestas-cliente.md, specs/contrato-mecanica.md, app/proyecto.py, requirements.txt, .env.example, render.yaml y .github/workflows.

## Restricciones
- El README tiene estas secciones, en este orden: Descripción, con el curso, la mecánica y a quién sirve; Funcionalidades, con una línea por historia de specs/spec.md; Requisitos; Ejecución local, con la creación del entorno virtual, la instalación de dependencias, la definición de SECRET_KEY y DOCENTE_CONTRASENA en PowerShell y el inicio del servidor; Pruebas, con pytest y Ruff; Despliegue, con Render, la variable DOCENTE_CONTRASENA y el CI; Dirección pública, tomada de URL_PUBLICA en app/proyecto.py; Limitaciones conocidas.
- En Limitaciones conocidas se explica que en Render la base de datos es SQLite en un disco temporal; que en el plan gratuito ese disco se borra con cada despliegue y al reactivar el servicio después de una suspensión por inactividad; que con él se pierden los intentos, y que el contenido inicial y el docente se crean de nuevo al iniciar. También se explica que GET /api/actividades es público y muestra las respuestas correctas, y que los aciertos de cada intento los envía el navegador.
- Cada comando va en un bloque de código y se puede copiar tal como está. Donde se necesite una contraseña o una clave, se escribe un valor de ejemplo entre corchetes, por ejemplo [contraseña del docente].
- Lenguaje académico, neutro e impersonal, sin expresiones coloquiales.
- Solo modifica README.md.

## Formato de salida
Antes de escribir, muestra el índice de secciones con una línea sobre el contenido de cada una y espera mi aprobación.

## Criterio de éxito
README.md tiene las ocho secciones, no contiene contraseñas ni claves reales, y python -m pytest -v y ruff check . siguen sin errores.

Resultado: Copilot mostró primero el índice de las ocho secciones y, tras aprobarlo, reescribió README.md. Se revisó la vista previa y no contiene contraseñas ni claves reales. Las pruebas y Ruff siguen sin errores.