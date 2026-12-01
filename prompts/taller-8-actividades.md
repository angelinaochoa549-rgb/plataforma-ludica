# Taller 8: especificación, modelo de datos y actividades

Curso: Matemáticas. Mecánica: Memoria de parejas.

## Especificación

**Objetivo:** redactar specs/spec.md con las seis historias del MVP.

**Herramienta y modelo:** Copilot con el modelo Auto (selección automática de Copilot).

**Prompt:**
```
## Rol
Actúa como analista de requisitos de software.

## Objetivo
Redactar en specs/spec.md la especificación del MVP de la plataforma, con la estructura que ya tiene ese archivo.

## Contexto
Lee AGENTS.md, specs/encargo.md, specs/ficha-mecanica.md, specs/dudas-encargo.md y specs/respuestas-cliente.md. Cuando una respuesta del cliente contradiga un supuesto de dudas-encargo.md, prevalece la respuesta del cliente.

## Restricciones
- Incluye exactamente estas seis historias de usuario:
H1. El docente gestiona las actividades del curso.
H2. La plataforma inicia con contenido del curso.
H3. El niño entra con el código de la clase, su alias y un avatar.
H4. El niño resuelve una actividad y sabe de inmediato si acertó.
H5. La plataforma aplica la regla de la mecánica.
H6. El docente consulta el progreso de cada niño.
- Cada historia tiene al menos dos criterios Dado/Cuando/Entonces, con los valores exactos de specs/respuestas-cliente.md.
- Todas las actividades son preguntas con 3 o 4 opciones y una respuesta correcta. Los demás tipos de actividad del encargo van en la sección Fuera de alcance.
- Las dudas que no responde el cliente van en Dudas abiertas, con el supuesto de dudas-encargo.md.
- No agregues funcionalidades que no estén en los documentos.
- En la tabla de Dudas abiertas, la columna Respuesta del cliente se renombra como Supuesto, porque esas dudas no tienen respuesta del cliente.
- Modifica solo specs/spec.md.

## Formato de salida
Antes de escribir, muestra la lista de historias con sus criterios resumidos en una línea cada uno y espera mi aprobación.

## Ejemplo
H5. Como niño, quiero que la plataforma repita las parejas que más me cuestan, para practicar lo que me falta.
- Dado que una pareja tiene 2 fallos, cuando el niño la descubre al primer intento, entonces su contador de fallos baja a 1.
- Dado que una pareja tiene 0 fallos, cuando el niño la descubre al primer intento, entonces su contador de fallos sigue en 0.

## Criterio de éxito
Las seis historias tienen al menos dos criterios cada una y ningún criterio usa términos vagos como rápido, fácil o adecuado.
```

**Resultado:** Copilot actualizó specs/spec.md (75 líneas agregadas y 10 eliminadas) con las seis historias de usuario, cada una con al menos dos criterios Dado/Cuando/Entonces, los requisitos, el alcance y la tabla de dudas con la columna Supuesto. Verificó que solo cambió ese archivo y que git diff --check pasaba. La tabla de Dudas abiertas quedó sin entradas porque dudas-encargo.md no contenía dudas concretas. Después se le pidió una lista de las seis historias con sus criterios resumidos para revisarlas. Se comprobó que H5 usara los valores de Memoria de parejas de respuestas-cliente.md (6 parejas, 12 cartas, contador de fallos) y no fue necesario corregir criterios.ssss