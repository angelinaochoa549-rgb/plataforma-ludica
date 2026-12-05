# Especificación

## Contexto

El cliente es una editorial de textos escolares de matemáticas para primaria que complementa sus libros con una plataforma web para colegios. La plataforma ayuda a que los niños practiquen y a que los docentes consulten el progreso de cada niño.

La plataforma tiene dos roles: docente y niño. El curso inicial es Matemáticas y la mecánica es Memoria de parejas. Durante el curso solo se usan datos ficticios.

## Historias de usuario

### H1. El docente gestiona las actividades del curso.

Como docente, quiero gestionar las actividades de mi curso, para que mi grupo practique matemáticas.

**Criterios de aceptación**

- Dado que el docente crea una actividad, cuando la guarda, entonces contiene al menos 5 preguntas.
- Dado que una actividad contiene una pregunta, cuando se consulta esa pregunta, entonces tiene un enunciado, de 3 a 4 opciones y una sola respuesta correcta.

### H2. La plataforma inicia con contenido del curso.

Como docente y niño, quiero que la plataforma tenga contenido inicial del curso, para poder iniciar con una clase, actividades y niños de ejemplo.

**Criterios de aceptación**

- Dada una base de datos vacía, cuando se inicia la aplicación, entonces carga una clase de ejemplo, 3 actividades de 5 preguntas del curso y 3 niños ficticios.
- Dada una base de datos que no está vacía, cuando se inicia la aplicación, entonces no carga ese contenido inicial.

### H3. El niño entra con el código de la clase, su alias y un avatar.

Como niño, quiero entrar con el código de mi clase, mi alias y un avatar, para identificarme en el curso sin usar correo.

**Criterios de aceptación**

- Dado un código de clase, cuando el niño lo escribe, entonces puede elegir su alias entre los niños de esa clase.
- Dada la lista de avatares, cuando el niño elige uno, entonces puede seleccionar colibri, tortuga, delfin, jaguar, buho o rana; la entrada no requiere correo.

### H4. El niño resuelve una actividad y sabe de inmediato si acertó.

Como niño, quiero responder las preguntas de una actividad y saber de inmediato si acerté, para conocer el resultado de cada respuesta.

**Criterios de aceptación**

- Dada una pregunta, cuando el niño selecciona la respuesta correcta, entonces la plataforma indica de inmediato que acertó.
- Dada una pregunta, cuando el niño selecciona una respuesta incorrecta, entonces la plataforma indica de inmediato que no acertó.
- Dada una actividad completada, cuando se registra el intento, entonces guarda los aciertos, el total de preguntas, la duración en segundos y la fecha.

### H5. La plataforma aplica la regla de la mecánica.

Como niño, quiero jugar Memoria de parejas, para practicar las preguntas del curso.

**Criterios de aceptación**

- Dadas las parejas disponibles, cuando inicia una partida, entonces el tablero tiene 6 parejas (12 cartas) y cada pareja contiene el enunciado y la respuesta correcta; las opciones de la pregunta son la respuesta correcta y 2 distractores.
- Dado un turno, cuando el niño voltea dos cartas que forman pareja, entonces quedan descubiertas; cuando no forman pareja, entonces se voltean de nuevo.
- Dado el contador de fallos de una pareja de un niño, cuando voltea una de sus cartas sin formar la pareja, entonces el contador suma 1; cuando descubre la pareja al primer intento, entonces el contador resta 1 sin bajar de 0.
- Dado el historial de fallos de un niño, cuando inicia la siguiente partida, entonces usa las 6 parejas con más fallos y, en caso de empate, las toma en el orden en que se crearon; con el contenido inicial hay 15 parejas disponibles.

### H6. El docente consulta el progreso de cada niño.

Como docente, quiero consultar el progreso de cada niño, para saber a quién reforzar.

**Criterios de aceptación**

- Dados los intentos de un niño, cuando el docente consulta su progreso, entonces el tiempo de juego es la suma de la duración de sus intentos y las actividades completadas se cuentan sin repetir.
- Dado un intento, cuando se consulta el porcentaje de aciertos, entonces se calcula como aciertos dividido por el total de preguntas, multiplicado por 100.

## Requisitos funcionales

| Código | Requisito | Historia |
| --- | --- | --- |
| RF1 | Permitir que el docente gestione actividades formadas por al menos 5 preguntas, cada una con enunciado, de 3 a 4 opciones y una respuesta correcta. | H1 |
| RF2 | Cargar, solo si la base de datos está vacía, una clase de ejemplo, 3 actividades de 5 preguntas del curso y 3 niños ficticios. | H2 |
| RF3 | Permitir que el niño entre con el código de clase, elija un alias de los niños de esa clase y seleccione uno de los 6 avatares. | H3 |
| RF4 | Informar de inmediato si la respuesta seleccionada es correcta y registrar al completar la actividad los aciertos, el total de preguntas, la duración en segundos y la fecha. | H4 |
| RF5 | Aplicar el tablero, las cartas, los contadores de fallos y la selección de parejas de la mecánica Memoria de parejas según sus criterios de aceptación. | H5 |
| RF6 | Mostrar el progreso por niño, calcular el tiempo de juego como la suma de las duraciones de sus intentos, contar las actividades completadas sin repetir y calcular el porcentaje de aciertos. | H6 |

## Requisitos no funcionales

| Código | Requisito | Cómo se verifica |
| --- | --- | --- |
| RNF1 | Durante el curso solo se usan datos ficticios. | Revisar los datos iniciales y los datos usados en las pruebas del curso. |
| RNF2 | La plataforma no muestra publicidad. | Revisar las pantallas de la plataforma. |

## Casos límite

- Si la base de datos no está vacía al iniciar, no se carga el contenido inicial.
- Si dos o más parejas tienen el mismo número de fallos, se conserva el orden en que se crearon para elegir las 6 de la siguiente partida.
- El contador de fallos de una pareja no baja de 0.

## Fuera de alcance

- Actividades que no sean preguntas con 3 o 4 opciones y una sola respuesta correcta.

## Criterios de terminado

- Las seis historias de usuario tienen al menos dos criterios de aceptación Dado/Cuando/Entonces.
- Las actividades cumplen el formato y el mínimo de preguntas definidos en H1.
- Los requisitos funcionales y no funcionales tienen un método de verificación explícito.

## Dudas abiertas

| Duda | Supuesto |
| --- | --- |
