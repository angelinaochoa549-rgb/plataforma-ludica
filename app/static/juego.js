const pantallaJuego = document.getElementById("juego");

if (pantallaJuego) {
  const actividadId = pantallaJuego.dataset.actividadId;
  const progreso = document.getElementById("progreso-preguntas");
  const enunciado = document.getElementById("enunciado-pregunta");
  const opciones = document.getElementById("opciones-pregunta");
  const retroalimentacion = document.getElementById("retroalimentacion");
  const inicio = Date.now();
  let preguntas = [];
  let indice = 0;
  let aciertos = 0;
  let enviando = false;

  async function cargarActividad() {
    try {
      const respuesta = await fetch(`/api/actividades/${actividadId}/jugar`);
      if (!respuesta.ok) throw new Error("No se pudo cargar la actividad.");
      const actividad = await respuesta.json();
      preguntas = actividad.preguntas;
      mostrarPregunta();
    } catch (error) {
      mostrarError(error.message);
    }
  }

  function mostrarPregunta() {
    if (indice >= preguntas.length) {
      registrarIntento();
      return;
    }

    const pregunta = preguntas[indice];
    progreso.textContent = `Pregunta ${indice + 1} de ${preguntas.length}`;
    enunciado.textContent = pregunta.enunciado;
    retroalimentacion.textContent = "";
    opciones.replaceChildren();

    pregunta.opciones.forEach((opcion) => {
      const boton = document.createElement("button");
      boton.className = "boton opcion-pregunta";
      boton.type = "button";
      boton.textContent = opcion;
      boton.addEventListener("click", () => responder(pregunta, opcion));
      opciones.append(boton);
    });
  }

  async function responder(pregunta, respuesta) {
    if (enviando) return;
    enviando = true;
    opciones.querySelectorAll("button").forEach((boton) => {
      boton.disabled = true;
    });

    try {
      const resultado = await fetch(
        `/api/actividades/${actividadId}/respuestas`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ pregunta_id: pregunta.id, respuesta }),
        },
      );
      if (!resultado.ok) throw new Error("No se pudo revisar tu respuesta.");

      const datos = await resultado.json();
      if (datos.correcta) {
        aciertos += 1;
        retroalimentacion.textContent = "¡Muy bien!";
      } else {
        retroalimentacion.textContent =
          `La respuesta correcta es: ${datos.respuesta_correcta}`;
      }

      window.setTimeout(() => {
        indice += 1;
        enviando = false;
        mostrarPregunta();
      }, 1000);
    } catch (error) {
      enviando = false;
      opciones.querySelectorAll("button").forEach((boton) => {
        boton.disabled = false;
      });
      mostrarError(error.message);
    }
  }

  async function registrarIntento() {
    const duracionSegundos = Math.floor((Date.now() - inicio) / 1000);
    progreso.textContent = "Actividad terminada";
    enunciado.textContent = "¡Terminaste!";
    opciones.replaceChildren();
    retroalimentacion.textContent = "Guardando tu resultado…";

    try {
      const respuesta = await fetch("/api/intentos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          actividad_id: Number(actividadId),
          aciertos,
          total: preguntas.length,
          duracion_segundos: duracionSegundos,
        }),
      });
      if (!respuesta.ok) throw new Error("No se pudo guardar tu intento.");

      retroalimentacion.textContent =
        `Obtuviste ${aciertos} de ${preguntas.length} aciertos.`;
    } catch (error) {
      mostrarError(error.message);
    }
  }

  function mostrarError(mensaje) {
    progreso.textContent = "";
    retroalimentacion.textContent = mensaje;
  }

  cargarActividad();
}
