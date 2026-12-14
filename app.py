import json
import os
import secrets
from datetime import datetime
from pathlib import Path

from flask import (Flask, abort, jsonify, redirect, render_template, request,
                   send_from_directory, session, url_for)
from werkzeug.utils import secure_filename

# ---------- Edita esto con tus datos ----------
PERFIL = {
    "sitio": "Física con Osiel",
    "nombre": "Osiel Alejandro Rico Martínez",
    "lema": "Comprender el universo, una idea a la vez.",
    "titulo": "Estudiante de Ciencias Físico-Matemáticas, UMSNH",
    "bio": [
        "Soy estudiante de la Licenciatura en Ciencias Físico Matemáticas de la Universidad Michoacana de San Nicolás de Hidalgo, originario de Michoacán, México.",
        "Mi interés por la ciencia nació de la curiosidad por comprender los fenómenos de la naturaleza y las leyes matemáticas que los describen. He participado en competencias de física y matemáticas que han marcado mi desarrollo científico.",
        "Me interesan la investigación, la divulgación y la enseñanza de la física, sobre todo generar oportunidades para jóvenes de comunidades rurales. Creo que el conocimiento debe compartirse y que el origen de una persona nunca debe limitar sus aspiraciones.",
    ],
    "datos": [("Universidad", "UMSNH"), ("Carrera", "Ciencias Físico Matemáticas"), ("Nivel", "Primer semestre")],
    "intereses": ["Física teórica", "Mecánica clásica", "Electromagnetismo", "Mecánica cuántica", "Termodinámica", "Relatividad", "Matemáticas"],
    "reconocimientos": [
        {"anio": "2026", "titulo": "Olimpiada Iberoamericana de Física", "detalle": "Mención honorífica · João Pessoa, Brasil", "tipo": "honor"},
        {"anio": "2026", "titulo": "Instituto Tecnológico de Morelia", "detalle": "Primer lugar en Detección de Talentos, área Físico-Matemática", "tipo": "oro"},
        {"anio": "2025", "titulo": "Olimpiada Nacional de Física", "detalle": "Medalla de bronce", "tipo": "bronce"},
        {"anio": "2025", "titulo": "Olimpiada Brasileña de Física en Línea", "detalle": "Medalla de bronce", "tipo": "bronce"},
        {"anio": "2023", "titulo": "Concurso Mexicano de Física", "detalle": "Medalla de plata nacional · Acapulco, Guerrero", "tipo": "plata"},
        {"anio": "Bachillerato", "titulo": "Presea Morelos al Mérito Académico", "detalle": "Promedio de 10 durante los tres años", "tipo": "honor"},
    ],
    "otros": [
        "Olimpiada Michoacana de Física: medalla de oro",
        "XXXVI Olimpiada Nacional de Física en línea: medalla de bronce",
        "Olimpiada Michoacana de Matemáticas: reconocimiento Cinta Blanca",
        "42.ª Jornada Cultural, Cívica y Deportiva: primer lugar estatal en Análisis de Fenómenos Físicos",
        "Concurso de Pensamiento Matemático III: primer lugar interno y tercer lugar estatal",
    ],
    "investigacion": {"estado": "Enviado a revista académica",
                      "texto": "Coautor de un artículo científico junto con Alfredo Raya Montaño, enviado a una revista académica. Mi interés se centra en la física teórica y las matemáticas."},
    "proyectos": [
        {"titulo": "Investigación", "estado": "Enviado a revista académica",
         "texto": "Coautor de un artículo científico junto con Alfredo Raya Montaño. Mi interés se centra en la física teórica y las matemáticas."},
        {"titulo": "Notas", "texto": "Apuntes y guías de entrenamiento para olimpiadas de física, junto con libros y ejercicios para estudiantes.",
         "enlace": "notas", "enlace_texto": "Ver notas y guías"},
        {"titulo": "Física con Osiel", "texto": "Portafolio académico y plataforma de divulgación científica para jóvenes interesados en la ciencia."},
    ],

    "contacto": [
        {"texto": "osielalejandroricomartinez@gmail.com", "etiqueta": "Correo", "clase": "correo", "ico": "@", "url": "mailto:osielalejandroricomartinez@gmail.com"},
        {"texto": "OsielAlejandro", "etiqueta": "GitHub", "clase": "github", "ico": "GH", "url": "https://github.com/OsielAlejandro"},
        {"texto": "Osiel Alejandro Rico Martínez", "etiqueta": "LinkedIn", "clase": "linkedin", "ico": "in", "url": "https://www.linkedin.com/in/osiel-alejandro-rico-martínez-23485b31b"},
        {"texto": "0009-0004-3997-3544", "etiqueta": "ORCID", "clase": "orcid", "ico": "iD", "url": "https://orcid.org/0009-0004-3997-3544"},
    ],
}
# La contraseña para subir y borrar archivos se define con la variable ADMIN_PASSWORD
PASSWORD = os.environ.get("ADMIN_PASSWORD", "Dgrayman100")
# -----------------------------------------------

BASE = Path(__file__).parent
UPLOADS = BASE / "uploads"
GUIAS = UPLOADS / "guias"
CONST = UPLOADS / "constancias"
CVDIR = UPLOADS / "cv"
GAL = UPLOADS / "galeria"
DATOS = UPLOADS / "datos.json"
for d in (GUIAS, CONST, CVDIR, GAL):
    d.mkdir(parents=True, exist_ok=True)
EXT_IMG = {"png", "jpg", "jpeg", "webp", "gif"}
EXT_CONST = {"png", "jpg", "jpeg", "webp", "pdf"}

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(16))
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024


def tamano(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} TB"


def listar():
    out = []
    for p in sorted(GUIAS.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
        if p.is_file():
            st = p.stat()
            out.append({"nombre": p.name, "tamano": tamano(st.st_size),
                        "fecha": datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y")})
    return out


def slug(r):
    return secure_filename(f'{r["anio"]}-{r["titulo"]}').lower()


def constancia(s):
    for p in CONST.glob(f"{s}.*"):
        return p.name
    return None


def cargar():
    try:
        d = json.loads(DATOS.read_text(encoding="utf-8"))
    except Exception:
        d = {}
    d.setdefault("reconocimientos", [])
    d.setdefault("galeria", {})
    return d


def guardar(d):
    DATOS.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def todos():
    fijos = [dict(r, slug=slug(r), const=constancia(slug(r)), extra=False) for r in PERFIL["reconocimientos"]]
    extras = [dict(x, slug=x["id"], const=constancia(x["id"]), extra=True) for x in cargar()["reconocimientos"]]
    lista = fijos + extras
    lista.sort(key=lambda r: int(r["anio"]) if str(r["anio"]).isdigit() else 0, reverse=True)
    return lista


def ext_de(f):
    return os.path.splitext(f.filename or "")[1].lower().lstrip(".") if f else ""


def cv_actual():
    return next((p.name for p in CVDIR.glob("cv.pdf")), None)


def fotos_lista():
    caps = cargar()["galeria"]
    return [{"nombre": p.name, "pie": caps.get(p.name, "")}
            for p in sorted(GAL.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True) if p.is_file()]


def requiere_admin(f):
    def envoltura(*a, **k):
        if not session.get("admin"):
            return jsonify(error="Inicia sesión para continuar."), 401
        return f(*a, **k)
    envoltura.__name__ = f.__name__
    return envoltura


def ctx(**kw):
    return dict(perfil=PERFIL, admin=session.get("admin", False), error=request.args.get("error"), **kw)


def destino():
    n = request.form.get("next", "/")
    return n if n.startswith("/") and not n.startswith("//") else "/"


@app.get("/")
def inicio():
    return render_template("inicio.html", **ctx(foto=(BASE / "static" / "foto.jpg").exists(), hay_cv=bool(cv_actual()),
                                                      fotos=fotos_lista()[:4], destacados=todos()[:3]))


@app.get("/sobre-mi")
def sobre_mi():
    return render_template("sobre_mi.html", **ctx())


@app.get("/reconocimientos")
def reconocimientos():
    return render_template("reconocimientos.html", **ctx(recs=todos()))


@app.get("/proyectos")
def proyectos():
    return render_template("proyectos.html", **ctx())


@app.get("/notas")
def notas():
    return render_template("notas.html", **ctx(archivos=listar()))


@app.post("/entrar")
def entrar():
    n = destino()
    if secrets.compare_digest(request.form.get("password", ""), PASSWORD):
        session["admin"] = True
        return redirect(n)
    return redirect(n.split("?")[0] + "?error=1")


@app.post("/salir")
def salir():
    session.clear()
    return redirect(destino())


@app.post("/subir")
@requiere_admin
def subir():
    guardados = []
    for f in request.files.getlist("archivos"):
        nombre = secure_filename(f.filename or "")
        if not nombre:
            continue
        destino = GUIAS / nombre
        base, ext = os.path.splitext(nombre)
        i = 1
        while destino.exists():
            destino = GUIAS / f"{base}-{i}{ext}"
            i += 1
        f.save(destino)
        guardados.append(destino.name)
    return jsonify(ok=True, archivos=guardados)


@app.get("/archivos/<path:nombre>")
def descargar(nombre):
    return send_from_directory(GUIAS, nombre, as_attachment=True)


@app.post("/borrar/<path:nombre>")
@requiere_admin
def borrar(nombre):
    ruta = GUIAS / secure_filename(nombre)
    if not ruta.is_file():
        abort(404)
    ruta.unlink()
    return jsonify(ok=True)


@app.get("/constancia/<slug>")
def constancia_ver(slug):
    nombre = constancia(secure_filename(slug))
    if not nombre:
        abort(404)
    return send_from_directory(CONST, nombre)


@app.post("/constancia/<slug>")
@requiere_admin
def constancia_subir(slug):
    if slug not in {r["slug"] for r in todos()}:
        abort(404)
    f = request.files.get("archivo")
    ext = os.path.splitext(f.filename or "")[1].lower().lstrip(".") if f else ""
    if ext not in EXT_CONST:
        return jsonify(error="Usa una imagen (PNG, JPG, WEBP) o un PDF."), 400
    for p in CONST.glob(f"{slug}.*"):
        p.unlink()
    f.save(CONST / f"{slug}.{ext}")
    return jsonify(ok=True)


@app.post("/constancia/<slug>/borrar")
@requiere_admin
def constancia_borrar(slug):
    for p in CONST.glob(f"{secure_filename(slug)}.*"):
        p.unlink()
    return jsonify(ok=True)


@app.post("/reconocimientos/nuevo")
@requiere_admin
def rec_nuevo():
    titulo = request.form.get("titulo", "").strip()[:140]
    if not titulo:
        return jsonify(error="Escribe el título del reconocimiento."), 400
    tipo = request.form.get("tipo", "honor")
    nuevo = {"id": "x" + secrets.token_hex(4), "titulo": titulo,
             "anio": request.form.get("anio", "").strip()[:12] or str(datetime.now().year),
             "detalle": request.form.get("detalle", "").strip()[:240],
             "tipo": tipo if tipo in {"oro", "plata", "bronce", "honor"} else "honor"}
    f = request.files.get("archivo")
    if f and f.filename:
        if ext_de(f) not in EXT_CONST:
            return jsonify(error="La constancia debe ser imagen o PDF."), 400
        f.save(CONST / f"{nuevo['id']}.{ext_de(f)}")
    d = cargar()
    d["reconocimientos"].append(nuevo)
    guardar(d)
    return jsonify(ok=True)


@app.post("/reconocimientos/<rid>/borrar")
@requiere_admin
def rec_borrar(rid):
    d = cargar()
    d["reconocimientos"] = [x for x in d["reconocimientos"] if x["id"] != rid]
    guardar(d)
    for p in CONST.glob(f"{secure_filename(rid)}.*"):
        p.unlink()
    return jsonify(ok=True)


@app.get("/cv")
def cv():
    return render_template("cv.html", **ctx(hay_cv=bool(cv_actual())))


@app.get("/cv/archivo")
def cv_archivo():
    if not cv_actual():
        abort(404)
    return send_from_directory(CVDIR, "cv.pdf", mimetype="application/pdf")


@app.post("/cv")
@requiere_admin
def cv_subir():
    f = request.files.get("archivo")
    if ext_de(f) != "pdf":
        return jsonify(error="El CV debe ser un archivo PDF."), 400
    f.save(CVDIR / "cv.pdf")
    return jsonify(ok=True)


@app.post("/cv/borrar")
@requiere_admin
def cv_borrar():
    (CVDIR / "cv.pdf").unlink(missing_ok=True)
    return jsonify(ok=True)


@app.get("/galeria")
def galeria():
    return render_template("galeria.html", **ctx(fotos=fotos_lista()))


@app.get("/galeria/foto/<path:nombre>")
def galeria_foto(nombre):
    return send_from_directory(GAL, nombre)


@app.post("/galeria")
@requiere_admin
def galeria_subir():
    pie = request.form.get("pie", "").strip()[:160]
    d = cargar()
    n = 0
    for f in request.files.getlist("fotos"):
        ext = ext_de(f)
        if ext not in EXT_IMG:
            continue
        nombre = f"{secrets.token_hex(6)}.{ext}"
        f.save(GAL / nombre)
        if pie:
            d["galeria"][nombre] = pie
        n += 1
    guardar(d)
    if not n:
        return jsonify(error="Elige imágenes PNG, JPG, WEBP o GIF."), 400
    return jsonify(ok=True)


@app.post("/galeria/borrar/<path:nombre>")
@requiere_admin
def galeria_borrar(nombre):
    (GAL / secure_filename(nombre)).unlink(missing_ok=True)
    d = cargar()
    d["galeria"].pop(nombre, None)
    guardar(d)
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True)
