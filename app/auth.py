from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required, login_user, logout_user

from app.models import Usuario

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario_id = request.form.get("usuario", "").strip()
        password = request.form.get("password", "")
        usuario = Usuario.query.get(usuario_id)
        if usuario and usuario.check_password(password):
            login_user(usuario)
            return redirect(request.args.get("next") or url_for("main.index"))
        flash("Usuario o contrasena incorrectos.", "danger")
    return render_template("auth/login.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
