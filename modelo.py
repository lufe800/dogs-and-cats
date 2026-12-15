import sqlite3


def conectar():
    conexion = sqlite3.connect("paseadores.db")
    conexion.row_factory = sqlite3.Row
    return conexion


def crear_tablas():
    conexion = conectar()
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS paseadores (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre   TEXT    NOT NULL,
            telefono TEXT    NOT NULL,
            zona     TEXT    NOT NULL,
            precio   INTEGER NOT NULL
        )
    """)
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS mascotas (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT    NOT NULL,
            raza   TEXT    NOT NULL,
            edad   INTEGER NOT NULL,
            dueno  TEXT    NOT NULL
        )
    """)
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS citas (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            mascota_id  INTEGER NOT NULL,
            paseador_id INTEGER NOT NULL,
            fecha       TEXT    NOT NULL,
            estado      TEXT    NOT NULL DEFAULT 'pendiente',
            FOREIGN KEY (mascota_id)  REFERENCES mascotas(id),
            FOREIGN KEY (paseador_id) REFERENCES paseadores(id)
        )
    """)
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS reservas (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            dueno       TEXT    NOT NULL,
            telefono    TEXT    NOT NULL,
            correo      TEXT    NOT NULL,
            mascota     TEXT    NOT NULL,
            tipo        TEXT    NOT NULL,
            tamano      TEXT    NOT NULL,
            fecha       TEXT    NOT NULL,
            hora        TEXT    NOT NULL,
            servicio    TEXT    NOT NULL,
            comentarios TEXT    NOT NULL DEFAULT '',
            estado      TEXT    NOT NULL DEFAULT 'pendiente',
            paseador_id INTEGER,
            creado     TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (paseador_id) REFERENCES paseadores(id) ON DELETE SET NULL
        )
    """)
    # Columnas nuevas para que las mascotas y las citas nacidas del formulario
    # público conserven todos los datos sin cambiar los registros existentes.
    _asegurar_columna(conexion, "mascotas", "tipo", "TEXT NOT NULL DEFAULT 'Perro'")
    _asegurar_columna(conexion, "mascotas", "tamano", "TEXT NOT NULL DEFAULT 'Mediano'")
    _asegurar_columna(conexion, "mascotas", "telefono", "TEXT NOT NULL DEFAULT ''")
    _asegurar_columna(conexion, "mascotas", "correo", "TEXT NOT NULL DEFAULT ''")
    _asegurar_columna(conexion, "citas", "hora", "TEXT NOT NULL DEFAULT ''")
    _asegurar_columna(conexion, "citas", "servicio", "TEXT NOT NULL DEFAULT 'Paseo individual'")
    _asegurar_columna(conexion, "citas", "comentarios", "TEXT NOT NULL DEFAULT ''")
    _asegurar_columna(conexion, "reservas", "mascota_id", "INTEGER")
    _asegurar_columna(conexion, "reservas", "cita_id", "INTEGER")
    _migrar_reservas_a_citas(conexion)
    conexion.close()


def _asegurar_columna(conexion, tabla, columna, definicion):
    columnas = {fila["name"] for fila in conexion.execute(f"PRAGMA table_info({tabla})")}
    if columna not in columnas:
        conexion.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {definicion}")


def _migrar_reservas_a_citas(conexion):
    """Convierte solicitudes anteriores en mascota y cita una sola vez."""
    reservas_pendientes = conexion.execute(
        "SELECT * FROM reservas WHERE cita_id IS NULL ORDER BY id"
    ).fetchall()
    for reserva in reservas_pendientes:
        paseador_id = reserva["paseador_id"]
        paseador_valido = conexion.execute(
            "SELECT id FROM paseadores WHERE id = ?", (paseador_id,)
        ).fetchone() if paseador_id is not None else None
        if paseador_valido is None:
            paseador_valido = conexion.execute(
                "SELECT id FROM paseadores ORDER BY id LIMIT 1"
            ).fetchone()
        # Una cita siempre requiere un paseador. Si aún no hay ninguno, se
        # conserva la solicitud para convertirla cuando se registre el primero.
        if paseador_valido is None:
            continue
        paseador_id = paseador_valido["id"]
        cursor_mascota = conexion.execute(
            """
            INSERT INTO mascotas (
                nombre, raza, edad, dueno, tipo, tamano, telefono, correo
            ) VALUES (?, ?, 0, ?, ?, ?, ?, ?)
            """,
            (
                reserva["mascota"], "No especificada", reserva["dueno"],
                reserva["tipo"], reserva["tamano"], reserva["telefono"], reserva["correo"],
            ),
        )
        mascota_id = cursor_mascota.lastrowid
        cursor_cita = conexion.execute(
            """
            INSERT INTO citas (
                mascota_id, paseador_id, fecha, estado, hora, servicio, comentarios
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                mascota_id, paseador_id, reserva["fecha"], reserva["estado"],
                reserva["hora"], reserva["servicio"], reserva["comentarios"],
            ),
        )
        conexion.execute(
            "UPDATE reservas SET mascota_id = ?, cita_id = ?, paseador_id = ? WHERE id = ?",
            (mascota_id, cursor_cita.lastrowid, paseador_id, reserva["id"]),
        )
    conexion.commit()


# PASEADORES

def guardar_paseador(nombre, telefono, zona, precio):
    conexion = conectar()
    cursor = conexion.execute(
        "INSERT INTO paseadores(nombre, telefono, zona, precio) VALUES (?, ?, ?, ?)",
        (nombre, telefono, zona, precio),
    )
    conexion.commit()
    _migrar_reservas_a_citas(conexion)
    conexion.close()
    return cursor.lastrowid


def consultar_paseadores_modelo():
    conexion = conectar()
    registros_paseadores = conexion.execute("SELECT * FROM paseadores").fetchall()
    conexion.close()
    return [dict(rp) for rp in registros_paseadores]


def consultar_paseador_por_nombre_modelo(nombre):
    conexion = conectar()
    registro_paseador = conexion.execute(
        "SELECT * FROM paseadores WHERE nombre = ?",
        (nombre,),
    ).fetchone()
    conexion.close()

    if registro_paseador is None:
        return None
    return dict(registro_paseador)


def existe_paseador_modelo(id):
    conexion = conectar()
    registro = conexion.execute(
        "SELECT 1 FROM paseadores WHERE id = ?",
        (id,),
    ).fetchone()
    conexion.close()
    return registro is not None


def actualizar_paseador_modelo(id, nombre, telefono, zona, precio):
    conexion = conectar()
    conexion.execute(
        "UPDATE paseadores SET nombre=?, telefono=?, zona=?, precio=? WHERE id=?",
        (nombre, telefono, zona, precio, id),
    )
    conexion.commit()
    conexion.close()


def eliminar_paseador_modelo(id):
    conexion = conectar()
    conexion.execute(
        "DELETE FROM reservas WHERE cita_id IN (SELECT id FROM citas WHERE paseador_id = ?)",
        (id,),
    )
    conexion.execute(
        "UPDATE reservas SET paseador_id = NULL WHERE paseador_id = ?",
        (id,),
    )
    cursor_citas = conexion.execute(
        "DELETE FROM citas WHERE paseador_id = ?",
        (id,),
    )
    cursor_paseador = conexion.execute(
        "DELETE FROM paseadores WHERE id = ?",
        (id,),
    )
    conexion.commit()
    conexion.close()
    return {
        "eliminado": cursor_paseador.rowcount > 0,
        "citas_eliminadas": cursor_citas.rowcount,
    }


# MASCOTAS

def guardar_mascota(nombre, raza, edad, dueno, tipo="Perro", tamano="Mediano", telefono="", correo=""):
    conexion = conectar()
    cursor = conexion.execute(
        """
        INSERT INTO mascotas(nombre, raza, edad, dueno, tipo, tamano, telefono, correo)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (nombre, raza, edad, dueno, tipo, tamano, telefono, correo),
    )
    conexion.commit()
    conexion.close()
    return cursor.lastrowid


def consultar_mascotas_modelo():
    conexion = conectar()
    registros_mascotas = conexion.execute("SELECT * FROM mascotas").fetchall()
    conexion.close()
    return [dict(rm) for rm in registros_mascotas]


def consultar_mascota_por_nombre_modelo(nombre):
    conexion = conectar()
    registro_mascota = conexion.execute(
        "SELECT * FROM mascotas WHERE nombre = ?",
        (nombre,),
    ).fetchone()
    conexion.close()

    if registro_mascota is None:
        return None
    return dict(registro_mascota)


def actualizar_mascota_modelo(id, nombre, raza, edad, dueno, tipo="Perro", tamano="Mediano", telefono="", correo=""):
    conexion = conectar()
    conexion.execute(
        """
        UPDATE mascotas
        SET nombre=?, raza=?, edad=?, dueno=?, tipo=?, tamano=?, telefono=?, correo=?
        WHERE id=?
        """,
        (nombre, raza, edad, dueno, tipo, tamano, telefono, correo, id),
    )
    conexion.commit()
    conexion.close()


def eliminar_mascota_modelo(id):
    conexion = conectar()
    conexion.execute(
        "DELETE FROM reservas WHERE mascota_id = ?",
        (id,),
    )
    cursor_citas = conexion.execute(
        "DELETE FROM citas WHERE mascota_id = ?",
        (id,),
    )
    cursor_mascota = conexion.execute(
        "DELETE FROM mascotas WHERE id = ?",
        (id,),
    )
    conexion.commit()
    conexion.close()
    return {
        "eliminado": cursor_mascota.rowcount > 0,
        "citas_eliminadas": cursor_citas.rowcount,
    }


# CITAS

def guardar_cita(mascota_id, paseador_id, fecha, estado="pendiente", hora="", servicio="Paseo individual", comentarios=""):
    conexion = conectar()
    cursor = conexion.execute(
        """
        INSERT INTO citas (mascota_id, paseador_id, fecha, estado, hora, servicio, comentarios)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (mascota_id, paseador_id, fecha, estado, hora, servicio, comentarios),
    )
    conexion.commit()
    conexion.close()
    return cursor.lastrowid


def consultar_citas_modelo():
    conexion = conectar()
    registros_citas = conexion.execute("SELECT * FROM citas").fetchall()
    conexion.close()
    return [dict(rc) for rc in registros_citas]


def consultar_citas_por_id_modelo(id):
    conexion = conectar()
    registro_cita = conexion.execute(
        "SELECT * FROM citas WHERE id = ?",
        (id,),
    ).fetchone()
    conexion.close()

    if registro_cita is None:
        return None
    return dict(registro_cita)


def actualizar_cita_modelo(id, mascota_id, paseador_id, fecha, estado, hora="", servicio="Paseo individual", comentarios=""):
    conexion = conectar()
    conexion.execute(
        """
        UPDATE citas
        SET mascota_id=?, paseador_id=?, fecha=?, estado=?, hora=?, servicio=?, comentarios=?
        WHERE id=?
        """,
        (mascota_id, paseador_id, fecha, estado, hora, servicio, comentarios, id),
    )
    conexion.execute(
        "UPDATE reservas SET mascota_id = ?, estado = ?, paseador_id = ? WHERE cita_id = ?",
        (mascota_id, estado, paseador_id, id),
    )
    conexion.commit()
    conexion.close()


def eliminar_cita_modelo(id):
    conexion = conectar()
    conexion.execute("DELETE FROM reservas WHERE cita_id = ?", (id,))
    cursor = conexion.execute(
        "DELETE FROM citas WHERE id = ?",
        (id,),
    )
    conexion.commit()
    conexion.close()
    return cursor.rowcount > 0


# RESERVAS DEL SITIO

def guardar_reserva(datos):
    conexion = conectar()
    try:
        paseador_id = int(datos["paseador_id"])
        cursor_mascota = conexion.execute(
            """
            INSERT INTO mascotas (
                nombre, raza, edad, dueno, tipo, tamano, telefono, correo
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datos["mascota"], datos["raza"], int(datos["edad"]), datos["dueno"],
                datos["tipo"], datos["tamano"], datos["telefono"], datos["correo"],
            ),
        )
        mascota_id = cursor_mascota.lastrowid
        cursor_cita = conexion.execute(
            """
            INSERT INTO citas (
                mascota_id, paseador_id, fecha, estado, hora, servicio, comentarios
            ) VALUES (?, ?, ?, 'pendiente', ?, ?, ?)
            """,
            (
                mascota_id, paseador_id, datos["fecha"], datos["hora"],
                datos["servicio"], datos.get("comentarios", ""),
            ),
        )
        cita_id = cursor_cita.lastrowid
        conexion.commit()
        return {"mascota_id": mascota_id, "cita_id": cita_id}
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


