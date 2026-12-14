# Mi página personal

1. Instala Flask: `py -m pip install -r requirements.txt`
2. Edita tus datos en `app.py` (bloque PERFIL).
3. Ejecuta: `python app.py` y abre http://127.0.0.1:5000
4. Inicia sesión (botón al final de cada página) para subir constancias, CV, guías y fotos.

La contraseña por defecto está en `app.py` (ADMIN_PASSWORD). Si publicas el código en GitHub,
quítala del archivo y defínela como variable de entorno en tu hosting.
Los archivos subidos se guardan en `uploads/`. Para publicarla usa gunicorn (`gunicorn app:app`).
Tipografías: Latin Modern Sans (encabezados, la del CV en LaTeX) y Times New Roman (texto).
