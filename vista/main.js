const API = "";

const estado = { paseadores: [], mascotas: [], citas: [], editando: null };
const porId = (id) => document.getElementById(id);
const escapar = (valor) => String(valor ?? "").replace(/[&<>"']/g, (caracter) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[caracter]);

async function api(ruta, opciones = {}) {
  const respuesta = await fetch(`${API}${ruta}`, {
    ...opciones,
    headers: { "Content-Type": "application/json", ...opciones.headers },
  });
  const datos = await respuesta.json().catch(() => ({}));
  if (!respuesta.ok) throw new Error(datos.detail || "No se pudo completar la solicitud.");
  return datos;
}

function avisar(mensaje, error = false) {
  let caja = porId("mensajeApp");
  if (!caja) {
    caja = document.createElement("p");
    caja.id = "mensajeApp";
    caja.setAttribute("role", "status");
    document.querySelector("main").prepend(caja);
  }
  caja.textContent = mensaje;
  caja.className = error ? "mensaje error" : "mensaje";
  window.setTimeout(() => { if (caja.textContent === mensaje) caja.textContent = ""; }, 5000);
}

async function ejecutar(accion) {
  try { return await accion(); }
  catch (error) { avisar(error.message, true); return null; }
}

async function cargarTodo() {
  const datos = await Promise.all([api("/paseadores"), api("/mascotas"), api("/citas")]);
  [estado.paseadores, estado.mascotas, estado.citas] = datos;
  renderizar();
}

function renderizar() {
  renderPaseadores();
  renderMascotas();
  renderCitas();
  llenarSelects();
}

function renderPaseadores() {
  porId("paseadores").innerHTML = estado.paseadores.length ? estado.paseadores.map((p) => `
    <article class="tarjeta">
      <div><h3>${escapar(p.nombre)}</h3><p>${escapar(p.telefono)} · ${escapar(p.zona)} · $${escapar(p.precio)}</p></div>
      <div class="acciones"><button type="button" data-editar="paseador" data-id="${p.id}">Editar</button><button type="button" class="peligro" data-eliminar="paseador" data-id="${p.id}">Eliminar</button></div>
    </article>`).join("") : '<p class="vacio">Aún no hay paseadores registrados.</p>';
}

function renderMascotas() {
  porId("mascotas").innerHTML = estado.mascotas.length ? estado.mascotas.map((m) => `
    <article class="tarjeta">
      <div><h3>${escapar(m.nombre)}</h3><p>${escapar(m.tipo)} · ${escapar(m.raza)} · ${m.edad === 0 && m.raza === "No especificada" ? "edad no registrada" : `${escapar(m.edad)} años`} · ${escapar(m.tamano)}</p><p>Dueño: ${escapar(m.dueno)}${m.telefono ? ` · ${escapar(m.telefono)}` : ""}${m.correo ? ` · ${escapar(m.correo)}` : ""}</p></div>
      <div class="acciones"><button type="button" data-editar="mascota" data-id="${m.id}">Editar</button><button type="button" class="peligro" data-eliminar="mascota" data-id="${m.id}">Eliminar</button></div>
    </article>`).join("") : '<p class="vacio">Aún no hay mascotas registradas.</p>';
}

function renderCitas() {
  porId("citas").innerHTML = estado.citas.length ? estado.citas.map((c) => {
    const mascota = estado.mascotas.find((m) => m.id === c.mascota_id);
    const paseador = estado.paseadores.find((p) => p.id === c.paseador_id);
    return `<article class="tarjeta">
      <div><h3>${escapar(mascota?.nombre || `Mascota #${c.mascota_id}`)} con ${escapar(paseador?.nombre || `Paseador #${c.paseador_id}`)}</h3>
      <p>${escapar(c.fecha)}${c.hora ? ` · ${escapar(c.hora)}` : ""} · ${escapar(c.servicio || "Paseo individual")} · <span class="estado">${escapar(c.estado)}</span></p>
      <p>Tutor: ${escapar(mascota?.dueno || "Sin datos")}${mascota?.telefono ? ` · ${escapar(mascota.telefono)}` : ""}${mascota?.correo ? ` · ${escapar(mascota.correo)}` : ""}${c.comentarios ? ` · ${escapar(c.comentarios)}` : ""}</p></div>
      <div class="acciones"><button type="button" data-editar="cita" data-id="${c.id}">Editar</button><button type="button" class="peligro" data-eliminar="cita" data-id="${c.id}">Eliminar</button></div>
    </article>`;
  }).join("") : '<p class="vacio">Aún no hay citas agendadas.</p>';
}

function llenarSelects() {
  const mascota = porId("citaMascota");
  const paseador = porId("citaPaseador");
  const valorMascota = mascota.value;
  const valorPaseador = paseador.value;
  mascota.innerHTML = '<option value="">Selecciona una mascota</option>' + estado.mascotas.map((m) => `<option value="${m.id}">${escapar(m.nombre)} · ${escapar(m.dueno)}</option>`).join("");
  paseador.innerHTML = '<option value="">Selecciona un paseador</option>' + estado.paseadores.map((p) => `<option value="${p.id}">${escapar(p.nombre)} · ${escapar(p.zona)}</option>`).join("");
  mascota.value = valorMascota;
  paseador.value = valorPaseador;
  porId("btnCita").disabled = !estado.mascotas.length || !estado.paseadores.length;
}

const formularios = {
  paseador: { form: "formPaseador", ruta: "/paseadores", campos: { nombre: "paseadorNombre", telefono: "paseadorTelefono", zona: "paseadorZona", precio: "paseadorPrecio" }, numericos: ["precio"] },
  mascota: { form: "formMascota", ruta: "/mascotas", campos: { nombre: "mascotaNombre", raza: "mascotaRaza", edad: "mascotaEdad", dueno: "mascotaDueno", tipo: "mascotaTipo", tamano: "mascotaTamano", telefono: "mascotaTelefono", correo: "mascotaCorreo" }, numericos: ["edad"] },
  cita: { form: "formCita", ruta: "/citas", campos: { mascota_id: "citaMascota", paseador_id: "citaPaseador", fecha: "citaFecha", hora: "citaHora", servicio: "citaServicio", comentarios: "citaComentarios", estado: "citaEstado" }, numericos: ["mascota_id", "paseador_id"] },
};

function valoresFormulario(tipo) {
  const config = formularios[tipo];
  const datos = {};
  for (const [campo, id] of Object.entries(config.campos)) {
    const valor = porId(id).value.trim();
    datos[campo] = config.numericos.includes(campo) ? Number(valor) : valor;
  }
  return datos;
}

function establecerFormulario(tipo, datos) {
  for (const [campo, id] of Object.entries(formularios[tipo].campos)) porId(id).value = datos[campo] ?? "";
}

function cancelarEdicion() {
  if (!estado.editando) return;
  porId(formularios[estado.editando.tipo].form).reset();
  estado.editando = null;
  document.querySelectorAll("form button[type=submit]").forEach((b) => { b.textContent = b.dataset.normal || "Guardar"; });
}

Object.entries(formularios).forEach(([tipo, config]) => {
  porId(config.form).addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const formulario = evento.currentTarget;
    const datos = valoresFormulario(tipo);
    const edicion = estado.editando?.tipo === tipo ? estado.editando.id : null;
    const resultado = await ejecutar(() => api(edicion ? `${config.ruta}/${edicion}` : config.ruta, {
      method: edicion ? "PUT" : "POST", body: JSON.stringify(datos),
    }));
    if (!resultado) return;
    formulario.reset();
    cancelarEdicion();
    await cargarTodo();
    avisar(edicion ? "Registro actualizado." : "Registro creado correctamente.");
  });
});

document.addEventListener("click", async (evento) => {
  const editar = evento.target.closest("[data-editar]");
  const eliminar = evento.target.closest("[data-eliminar]");
  if (editar) {
    const tipo = editar.dataset.editar;
    const colecciones = { paseador: estado.paseadores, mascota: estado.mascotas, cita: estado.citas };
    const registro = colecciones[tipo].find((item) => item.id === Number(editar.dataset.id));
    if (!registro) return;
    cancelarEdicion();
    estado.editando = { tipo, id: registro.id };
    if (tipo === "cita") {
      llenarSelects();
      establecerFormulario(tipo, registro);
    } else establecerFormulario(tipo, registro);
    const boton = porId(formularios[tipo].form).querySelector("button[type=submit]");
    boton.dataset.normal = boton.dataset.normal || boton.textContent;
    boton.textContent = "Actualizar";
    porId(formularios[tipo].form).scrollIntoView({ behavior: "smooth", block: "center" });
    return;
  }
  if (eliminar) {
    const tipo = eliminar.dataset.eliminar;
    const id = Number(eliminar.dataset.id);
    if (!window.confirm("¿Eliminar este registro? Las citas asociadas también se eliminarán.")) return;
    const rutas = { paseador: "/paseadores", mascota: "/mascotas", cita: "/citas" };
    const ruta = rutas[tipo];
    const resultado = await ejecutar(() => api(`${ruta}/${id}`, { method: "DELETE" }));
    if (!resultado) return;
    if (estado.editando?.id === id && estado.editando.tipo === tipo) cancelarEdicion();
    await cargarTodo();
    avisar("Registro eliminado correctamente.");
  }
});

document.querySelectorAll("form").forEach((form) => form.addEventListener("reset", () => {
  window.setTimeout(() => { if (estado.editando?.tipo === form.id.replace("form", "").toLowerCase()) cancelarEdicion(); }, 0);
}));

cargarTodo().catch((error) => avisar(`No se pudo conectar con la API: ${error.message}`, true));
