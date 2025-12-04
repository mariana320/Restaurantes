from flask import Flask, render_template, request, redirect, url_for, flash, session
import json
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"
DATA_FILE = "restaurantes.json"

# ----------------------------
# Funciones para cargar y guardar
# ----------------------------
def cargar_restaurantes():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_restaurantes(restaurantes):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(restaurantes, f, indent=4, ensure_ascii=False)

# ----------------------------
# Página principal con buscador
# ----------------------------
@app.route("/", methods=["GET"])
def index():
    busqueda = request.args.get("busqueda", "").lower()
    restaurantes = cargar_restaurantes()
    if busqueda:
        restaurantes = [r for r in restaurantes if busqueda in r["nombre"].lower() or busqueda in r["tipo"].lower()]
    return render_template("index.html", restaurantes=restaurantes, busqueda=busqueda)

# ----------------------------
# Login para Admin
# ----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = request.form["usuario"]
        contrasena = request.form["contrasena"]
        if usuario == "mariana" and contrasena == "12345":
            session["admin"] = True
            return redirect(url_for("admin"))
        else:
            error = "Usuario o contraseña incorrectos"
    return render_template("login.html", error=error)

# ----------------------------
# Logout Admin
# ----------------------------
@app.route("/logout")
def logout():
    session.pop("admin", None)
    flash("Sesión cerrada exitosamente")
    return redirect(url_for("index"))

# ----------------------------
# Página admin para agregar restaurantes
# ----------------------------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("admin"):  # Verifica que esté logueado
        flash("Debes iniciar sesión como admin")
        return redirect(url_for("login"))

    if request.method == "POST":
        nombre = request.form["nombre"]
        tipo = request.form["tipo"]
        calificacion = request.form.get("calificacion", "")
        direccion = request.form["direccion"]
        comentario = request.form.get("comentario", "")

        if not nombre or not tipo or not direccion:
            flash("Por favor completa los campos obligatorios")
            return redirect(url_for("admin"))

        restaurantes = cargar_restaurantes()
        nuevo_id = max([r.get("id", 0) for r in restaurantes], default=0) + 1

        restaurantes.append({
            "id": nuevo_id,
            "nombre": nombre,
            "tipo": tipo,
            "calificacion": calificacion,
            "direccion": direccion,
            "comentario": comentario
        })
        guardar_restaurantes(restaurantes)
        flash("Restaurante agregado exitosamente")
        return redirect(url_for("index"))

    return render_template("admin.html")

# ----------------------------
# Ejecutar app
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)
