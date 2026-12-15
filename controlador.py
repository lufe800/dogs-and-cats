from fastapi import HTTPException
import modelo


def revisar(datos, campos):
    for campo in campos:
        if campo not in datos:
            raise HTTPException(
                status_code=400,
                detail=f"El dato '{campo}' no se encuentra",
            )


# PASEADORES

def crear_paseador(datos):
    revisar(datos, ["nombre", "telefono", "zona", "precio"])
    nuevo_id = modelo.guardar_paseador(
        datos["nombre"],
        datos["telefono"],
        datos["zona"],
        datos["precio"],
    )
    return {"mensaje": "Registro creado correctamente.", "id": nuevo_id}


def consultar_paseadores_controlador():
    return modelo.consultar_paseadores_modelo()


def consultar_paseador_por_nombre_controlador(nombre: str):
    paseador = modelo.consultar_paseador_por_nombre_modelo(nombre)
    if paseador is None:
        raise HTTPException(status_code=404, detail="Paseador no encontrado")
    return paseador


def actualizar_paseador_controlador(id: int, datos: dict):
    revisar(datos, ["nombre", "telefono", "zona", "precio"])
    modelo.actualizar_paseador_modelo(
        id,
        datos["nombre"],
        datos["telefono"],
        datos["zona"],
        datos["precio"],
    )
    return {"mensaje": "Registro actualizado correctamente.", "id": id}


def eliminar_paseador_controlador(id: int):
    resultado = modelo.eliminar_paseador_modelo(id)
    if not resultado["eliminado"]:
        raise HTTPException(status_code=404, detail="Paseador no encontrado")
    return {
        "mensaje": "Paseador eliminado correctamente.",
        "id": id,
        "citas_eliminadas": resultado["citas_eliminadas"],
    }


# MASCOTAS

def crear_mascota(datos):
    revisar(datos, ["nombre", "raza", "edad", "dueno"])
    nuevo_id = modelo.guardar_mascota(
        datos["nombre"],
        datos["raza"],
        datos["edad"],
        datos["dueno"],
        datos.get("tipo", "Perro"),
        datos.get("tamano", "Mediano"),
        datos.get("telefono", ""),
        datos.get("correo", ""),
    )
    return {"mensaje": "Registro creado correctamente.", "id": nuevo_id}


def consultar_mascotas_controlador():
    return modelo.consultar_mascotas_modelo()


def consultar_mascota_por_nombre_controlador(nombre: str):
    mascota = modelo.consultar_mascota_por_nombre_modelo(nombre)
    if mascota is None:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    return mascota


def actualizar_mascota_controlador(id: int, datos: dict):
    revisar(datos, ["nombre", "raza", "edad", "dueno"])
    modelo.actualizar_mascota_modelo(
        id,
        datos["nombre"],
        datos["raza"],
        datos["edad"],
        datos["dueno"],
        datos.get("tipo", "Perro"),
        datos.get("tamano", "Mediano"),
        datos.get("telefono", ""),
        datos.get("correo", ""),
    )
    return {"mensaje": "Registro actualizado correctamente.", "id": id}


def eliminar_mascota_controlador(id: int):
    resultado = modelo.eliminar_mascota_modelo(id)
    if not resultado["eliminado"]:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    return {
        "mensaje": "Mascota eliminada correctamente.",
        "id": id,
        "citas_eliminadas": resultado["citas_eliminadas"],
    }


# CITAS

def crear_cita(datos):
    revisar(datos, ["mascota_id", "paseador_id", "fecha", "estado"])
    nuevo_id = modelo.guardar_cita(
        datos["mascota_id"],
        datos["paseador_id"],
        datos["fecha"],
        datos["estado"],
        datos.get("hora", ""),
        datos.get("servicio", "Paseo individual"),
        datos.get("comentarios", ""),
    )
    return {"mensaje": "Registro creado correctamente.", "id": nuevo_id}


def consultar_citas_controlador():
    return modelo.consultar_citas_modelo()


def consultar_cita_por_id_controlador(id: int):
    cita = modelo.consultar_citas_por_id_modelo(id)
    if cita is None:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    return cita


def actualizar_cita_controlador(id: int, datos: dict):
    revisar(datos, ["mascota_id", "paseador_id", "fecha", "estado"])
    modelo.actualizar_cita_modelo(
        id,
        datos["mascota_id"],
        datos["paseador_id"],
        datos["fecha"],
        datos["estado"],
        datos.get("hora", ""),
        datos.get("servicio", "Paseo individual"),
        datos.get("comentarios", ""),
    )
    return {"mensaje": "Registro actualizado correctamente.", "id": id}


def eliminar_cita_controlador(id: int):
    eliminado = modelo.eliminar_cita_modelo(id)
    if not eliminado:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    return {"mensaje": "Cita eliminada correctamente.", "id": id}


# RESERVAS DEL SITIO

def crear_reserva(datos: dict):
    revisar(datos, [
        "dueno", "telefono", "correo", "mascota", "raza", "edad", "tipo",
        "tamano", "fecha", "hora", "servicio", "paseador_id",
    ])
    try:
        paseador_id = int(datos["paseador_id"])
        edad = int(datos["edad"])
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="La edad o el paseador no son válidos")
    if edad < 0:
        raise HTTPException(status_code=400, detail="La edad no puede ser negativa")
    if not modelo.existe_paseador_modelo(paseador_id):
        raise HTTPException(status_code=404, detail="El paseador seleccionado no existe")
    datos = {**datos, "paseador_id": paseador_id, "edad": edad}
    ids = modelo.guardar_reserva(datos)
    return {
        "mensaje": "Reserva guardada como mascota y cita.",
        "id": ids["cita_id"],
        "cita_id": ids["cita_id"],
        "mascota_id": ids["mascota_id"],
    }


