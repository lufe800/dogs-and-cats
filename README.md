# Dogs and Cats

Aplicación para gestionar paseos de mascotas en Pereira y Dosquebradas.

## Ejecutar localmente

1. Crea y activa un entorno virtual de Python.
2. Instala dependencias con `pip install -r requirements.txt`.
3. Inicia la aplicación con `uvicorn main:app --reload`.
4. Abre `http://127.0.0.1:8000/`.

La página pública permite registrar una reserva, que crea el perfil de la mascota y una cita. El panel de administración está en `http://127.0.0.1:8000/admin/` y permite gestionar paseadores, mascotas y citas.

La base SQLite `paseadores.db` se crea localmente y no se incluye en Git.
