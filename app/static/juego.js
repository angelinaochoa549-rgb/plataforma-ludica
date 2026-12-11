const pantallaJuego = document.getElementById("juego");

if (pantallaJuego) {
  const actividadId = pantallaJuego.dataset.actividadId;
  const progresoParejas = document.getElementById("progreso-parejas");
  const estadoMecanica = document.getElementById("estado-mecanica");
  const tablero = document.getElementById("tablero-parejas");
  const retroalimentacion = document.getElementById("retroalimentacion");
  const inicio = Date.now();
  const fallidasEnPartida = new Set();
  let parejas = [];
  let cartas = [];
  let seleccionadas = [];
  let aciertos = 0;
  let interaccionBloqueada = false;
  let juegoTerminado = false;

  async function cargarTablero() {
    try {
      const respuesta = await fetch(
        `/api/actividades/${actividadId}/tablero`,
      );
      if (!respuesta.ok) throw new Error("No se pudo cargar el tablero.");
      const datos = await respuesta.json();
      parejas = datos.parejas;
      if (parejas.length === 0) throw new Error("Esta actividad no tiene parejas.");

      progresoParejas.textContent = `Parejas por descubrir: ${parejas.length}`;
      crearCartas();
      await actualizarEstadoMecanica();
    } catch (error) {
      mostrarError(error.message);
    }
  }

  function crearCartas() {
    cartas = parejas.flatMap((pareja) => [
      { preguntaId: pareja.pregunta_id, lado: "enunciado", texto: pareja.enunciado },
      { preguntaId: pareja.pregunta_id, lado: "respuesta", texto: pareja.respuesta },
    ]);

    for (let indice = cartas.length - 1; indice > 0; indice -= 1) {
      const indiceAleatorio = Math.floor(Math.random() * (indice + 1));
      [cartas[indice], cartas[indiceAleatorio]] = [
        cartas[indiceAleatorio],
        cartas[indice],
      ];
    }

    tablero.replaceChildren();
    cartas.forEach((carta) => {
      const boton = document.createElement("button");
      boton.className = "carta";
      boton.type = "button";
      boton.textContent = "Voltear";
      boton.setAttribute("aria-label", "Carta boca abajo");
      boton.setAttribute("aria-pressed", "false");
      boton.addEventListener("click", () => seleccionarCarta(boton, carta));
      tablero.append(boton);
    });
  }

  async function seleccionarCarta(boton, carta) {
    if (
      interaccionBloqueada ||
      juegoTerminado ||
      boton.disabled ||
      seleccionadas.some((seleccion) => seleccion.boton === boton)
    ) {
      return;
    }

    revelarCarta(boton, carta);
    seleccionadas.push({ boton, carta });
    if (seleccionadas.length !== 2) return;

    interaccionBloqueada = true;
    const [primera, segunda] = seleccionadas;
    const formanPareja =
      primera.carta.preguntaId === segunda.carta.preguntaId &&
      primera.carta.lado !== segunda.carta.lado;

    if (formanPareja) {
      await descubrirPareja(primera, segunda);
    } else {
      await registrarFallo(primera, segunda);
    }
  }

  function revelarCarta(boton, carta) {
    boton.textContent = carta.texto;
    boton.classList.add("carta--visible");
    boton.setAttribute("aria-label", carta.texto);
    boton.setAttribute("aria-pressed", "true");
  }

  async function descubrirPareja(primera, segunda) {
    primera.boton.disabled = true;
    segunda.boton.disabled = true;
    primera.boton.classList.add("carta--descubierta");
    segunda.boton.classList.add("carta--descubierta");
    retroalimentacion.textContent = "¡Encontraste una pareja!";

    if (!fallidasEnPartida.has(primera.carta.preguntaId)) {
      try {
        await enviarResultado(primera.carta.preguntaId, true);
        aciertos += 1;
        await actualizarEstadoMecanica();
      } catch (error) {
        terminarConError(error.message);
        return;
      }
    }

    seleccionadas = [];
    interaccionBloqueada = false;
    if (tablero.querySelectorAll(".carta--descubierta").length === cartas.length) {
      await registrarIntento();
    }
  }

  async function registrarFallo(primera, segunda) {
    const ids = [primera.carta.preguntaId, segunda.carta.preguntaId];
    ids.forEach((preguntaId) => fallidasEnPartida.add(preguntaId));
    try {
      const resultados = await Promise.all(
        ids.map((preguntaId) => enviarResultado(preguntaId, false)),
      );
      const totalFallos = resultados.reduce(
        (total, resultado) => total + resultado.fallos,
        0,
      );
      retroalimentacion.textContent =
        `No forman pareja. Revisa las cartas que tienen ${totalFallos} fallos en total.`;
      await actualizarEstadoMecanica();
      window.setTimeout(() => {
        seleccionadas.forEach(({ boton }) => ocultarCarta(boton));
        seleccionadas = [];
        interaccionBloqueada = false;
      }, 1000);
    } catch (error) {
      terminarConError(error.message);
    }
  }

  function ocultarCarta(boton) {
    boton.textContent = "Voltear";
    boton.classList.remove("carta--visible");
    boton.setAttribute("aria-label", "Carta boca abajo");
    boton.setAttribute("aria-pressed", "false");
  }

  async function enviarResultado(preguntaId, primerIntento) {
    const respuesta = await fetch("/api/memoria/resultado", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pregunta_id: preguntaId,
        primer_intento: primerIntento,
      }),
    });
    if (!respuesta.ok) throw new Error("No se pudo guardar el resultado de la pareja.");
    return respuesta.json();
  }

  async function actualizarEstadoMecanica() {
    const respuesta = await fetch("/api/progreso");
    if (!respuesta.ok) throw new Error("No se pudo consultar tu progreso.");
    const datos = await respuesta.json();
    const idsActividad = new Set(parejas.map((pareja) => String(pareja.pregunta_id)));
    const pendientes = Object.keys(datos.fallos).filter((preguntaId) =>
      idsActividad.has(preguntaId),
    ).length;

    estadoMecanica.textContent = pendientes
      ? `Parejas de esta actividad con fallos pendientes: ${pendientes}.`
      : "No tienes parejas con fallos pendientes en esta actividad.";
  }

  async function registrarIntento() {
    juegoTerminado = true;
    const duracionSegundos = Math.floor((Date.now() - inicio) / 1000);
    progresoParejas.textContent = "Tablero terminado";
    retroalimentacion.textContent = "Guardando tu resultado…";

    try {
      const respuesta = await fetch("/api/intentos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          actividad_id: Number(actividadId),
          aciertos,
          total: parejas.length,
          duracion_segundos: duracionSegundos,
        }),
      });
      if (!respuesta.ok) throw new Error("No se pudo guardar tu intento.");
      retroalimentacion.textContent =
        `Obtuviste ${aciertos} de ${parejas.length} parejas al primer intento.`;
    } catch (error) {
      terminarConError(error.message);
    }
  }

  function terminarConError(mensaje) {
    juegoTerminado = true;
    mostrarError(mensaje);
  }

  function mostrarError(mensaje) {
    estadoMecanica.textContent = "";
    retroalimentacion.textContent = mensaje;
  }

  cargarTablero();
}
