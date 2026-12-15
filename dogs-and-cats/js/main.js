/* ===== MENÚ MÓVIL ===== */
const botonMenu = document.querySelector(".menu-toggle");
const menu = document.querySelector(".menu");
const reducirMovimiento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

botonMenu.addEventListener("click", () => {
  const abierto = botonMenu.getAttribute("aria-expanded") !== "true";
  botonMenu.setAttribute("aria-expanded", String(abierto));
  botonMenu.setAttribute("aria-label", abierto ? "Cerrar menú" : "Abrir menú");
  menu.classList.toggle("abierto", abierto);
});

menu.querySelectorAll("a").forEach((enlace) => enlace.addEventListener("click", () => {
  menu.classList.remove("abierto");
  botonMenu.setAttribute("aria-expanded", "false");
  botonMenu.setAttribute("aria-label", "Abrir menú");
}));

/* ===== CARRUSEL DE PORTADA ===== */
function iniciarCarrusel() {
  const carrusel = document.querySelector(".carrusel");
  const diapositivas = [...carrusel.querySelectorAll(".diapositiva")];
  const puntos = [...carrusel.querySelectorAll(".carrusel__punto")];
  const numero = document.getElementById("numeroDiapositiva");
  let actual = 0;
  let temporizador;
  let toqueInicial = null;

  function mostrar(indice) {
    actual = (indice + diapositivas.length) % diapositivas.length;
    diapositivas.forEach((diapositiva, posicion) => {
      const activa = posicion === actual;
      diapositiva.classList.toggle("diapositiva--activa", activa);
      diapositiva.setAttribute("aria-hidden", String(!activa));
    });
    puntos.forEach((punto, posicion) => {
      const activo = posicion === actual;
      punto.classList.toggle("activo", activo);
      if (activo) punto.setAttribute("aria-current", "true");
      else punto.removeAttribute("aria-current");
    });
    numero.textContent = String(actual + 1);
  }

  function pausar() { window.clearInterval(temporizador); }
  function reanudar() {
    pausar();
    if (!reducirMovimiento && !document.hidden) {
      temporizador = window.setInterval(() => mostrar(actual + 1), 6000);
    }
  }

  carrusel.querySelector("[data-anterior]").addEventListener("click", () => { mostrar(actual - 1); reanudar(); });
  carrusel.querySelector("[data-siguiente]").addEventListener("click", () => { mostrar(actual + 1); reanudar(); });
  puntos.forEach((punto) => punto.addEventListener("click", () => { mostrar(Number(punto.dataset.ir)); reanudar(); }));
  carrusel.addEventListener("mouseenter", pausar);
  carrusel.addEventListener("mouseleave", reanudar);
  carrusel.addEventListener("focusin", pausar);
  carrusel.addEventListener("focusout", (evento) => { if (!carrusel.contains(evento.relatedTarget)) reanudar(); });
  carrusel.addEventListener("touchstart", (evento) => { toqueInicial = evento.changedTouches[0].clientX; }, { passive: true });
  carrusel.addEventListener("touchend", (evento) => {
    if (toqueInicial === null) return;
    const movimiento = evento.changedTouches[0].clientX - toqueInicial;
    if (Math.abs(movimiento) > 45) mostrar(actual + (movimiento < 0 ? 1 : -1));
    toqueInicial = null;
    reanudar();
  }, { passive: true });
  document.addEventListener("visibilitychange", reanudar);
  mostrar(0);
  reanudar();
}

iniciarCarrusel();

/* ===== SERVICIOS: CADA BOTÓN PRESELECCIONA SU OPCIÓN ===== */
const selectorServicio = document.getElementById("servicioReserva");
document.querySelectorAll("[data-servicio]").forEach((enlace) => {
  enlace.addEventListener("click", () => {
    selectorServicio.value = enlace.dataset.servicio;
  });
});

/* ===== CARGAR PASEADORES PARA LA RESERVA ===== */
const formulario = document.getElementById("formularioReserva");
const selectorPaseador = formulario.elements.paseador_id;
const botonEnviar = formulario.querySelector("button[type=submit]");
const respuesta = document.getElementById("respuestaFormulario");
const errorPrivacidad = document.getElementById("errorPrivacidad");

const escapar = (texto) => String(texto).replace(/[&<>"']/g, (caracter) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[caracter]);

async function cargarPaseadores() {
  try {
    const respuestaApi = await fetch("/paseadores");
    if (!respuestaApi.ok) throw new Error("No se pudieron cargar los paseadores.");
    const paseadores = await respuestaApi.json();
    selectorPaseador.innerHTML = '<option value="" disabled selected>Selecciona un paseador</option>' +
      paseadores.map((paseador) => `<option value="${paseador.id}">${escapar(paseador.nombre)} · ${escapar(paseador.zona)}</option>`).join("");
    if (!paseadores.length) {
      selectorPaseador.innerHTML = '<option value="" disabled selected>No hay paseadores registrados</option>';
      respuesta.innerHTML = 'Para reservar, primero <a href="/admin/">registra un paseador en el panel</a>.';
      return;
    }
    botonEnviar.disabled = false;
  } catch (error) {
    selectorPaseador.innerHTML = '<option value="" disabled selected>No se pudieron cargar</option>';
    respuesta.textContent = `${error.message} Comprueba que el servidor esté activo.`;
    respuesta.classList.add("error");
  }
}

/* ===== GUARDAR LA MASCOTA Y LA CITA JUNTAS ===== */
formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  errorPrivacidad.textContent = "";
  respuesta.classList.remove("error");

  if (!formulario.reportValidity()) return;
  if (!formulario.elements.privacidad.checked) {
    errorPrivacidad.textContent = "Autoriza el uso de tus datos para registrar la reserva.";
    formulario.elements.privacidad.focus();
    return;
  }

  const datos = Object.fromEntries(new FormData(formulario).entries());
  delete datos.privacidad;
  respuesta.textContent = "Guardando la mascota y su cita…";
  botonEnviar.disabled = true;

  try {
    const respuestaApi = await fetch("/reservas", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(datos),
    });
    const resultado = await respuestaApi.json().catch(() => ({}));
    if (!respuestaApi.ok) throw new Error(resultado.detail || "No se pudo guardar la reserva.");
    respuesta.textContent = `Listo: la mascota quedó registrada y se creó la cita #${resultado.cita_id}. Puedes revisar ambas en el panel de gestión.`;
    formulario.reset();
    selectorPaseador.value = "";
  } catch (error) {
    respuesta.textContent = `${error.message} Inténtalo de nuevo.`;
    respuesta.classList.add("error");
  } finally {
    botonEnviar.disabled = false;
  }
});

/* ===== FECHA MÍNIMA Y AÑO DEL PIE ===== */
const fecha = formulario.elements.fecha;
const ahora = new Date();
fecha.min = new Date(ahora.getTime() - ahora.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
document.getElementById("anio").textContent = String(new Date().getFullYear());
cargarPaseadores();
