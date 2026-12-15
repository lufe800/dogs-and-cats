from fastapi import FastAPI, Body
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import modelo
import controlador

app = FastAPI()
modelo.crear_tablas()
CARPETA_PROYECTO = Path(__file__).resolve().parent


# PASEADORES

@app.post("/paseadores")
def crear_paseador(dato: dict = Body()):
    return controlador.crear_paseador(dato)


@app.get("/paseadores")
def consulta_paseadores():
    return controlador.consultar_paseadores_controlador()


@app.get("/paseador/{nombre}")
def consulta_paseador(nombre: str):
    return controlador.consultar_paseador_por_nombre_controlador(nombre)


@app.put("/paseadores/{id}")
def actualizar_paseador(id: int, dato: dict = Body()):
    return controlador.actualizar_paseador_controlador(id, dato)


@app.delete("/paseadores/{id}")
def eliminar_paseador(id: int):
    return controlador.eliminar_paseador_controlador(id)


# MASCOTAS

@app.post("/mascotas")
def crear_mascota(dato: dict = Body()):
    return controlador.crear_mascota(dato)


@app.get("/mascotas")
def consulta_mascotas():
    return controlador.consultar_mascotas_controlador()


@app.get("/mascota/{nombre}")
def consulta_mascota(nombre: str):
    return controlador.consultar_mascota_por_nombre_controlador(nombre)


@app.put("/mascotas/{id}")
def actualizar_mascota(id: int, dato: dict = Body()):
    return controlador.actualizar_mascota_controlador(id, dato)


@app.delete("/mascotas/{id}")
def eliminar_mascota(id: int):
    return controlador.eliminar_mascota_controlador(id)


# CITAS

@app.post("/citas")
def crear_cita(dato: dict = Body()):
    return controlador.crear_cita(dato)


@app.get("/citas")
def consulta_citas():
    return controlador.consultar_citas_controlador()


@app.get("/cita/{id}")
def consulta_cita(id: int):
    return controlador.consultar_cita_por_id_controlador(id)


@app.put("/citas/{id}")
def actualizar_cita(id: int, dato: dict = Body()):
    return controlador.actualizar_cita_controlador(id, dato)


@app.delete("/citas/{id}")
def eliminar_cita(id: int):
    return controlador.eliminar_cita_controlador(id)


# RESERVAS DEL SITIO

@app.post("/reservas")
def crear_reserva(dato: dict = Body()):
    return controlador.crear_reserva(dato)


# Sitio de presentación y panel de administración
@app.get("/", include_in_schema=False)
def inicio():
    return RedirectResponse(url="/dogs-and-cats/", status_code=307)


app.mount(
    "/dogs-and-cats",
    StaticFiles(directory=str(CARPETA_PROYECTO / "dogs-and-cats"), html=True),
    name="sitio",
)
app.mount(
    "/admin",
    StaticFiles(directory=str(CARPETA_PROYECTO / "vista"), html=True),
    name="administracion",
)
