from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app.decorators import admin_required
from app.extensions import db
from app.models import Rol, Usuario

bp = Blueprint("usuarios", __name__)


@bp.route("/")
@login_required
@admin_required
def listar():
    usuarios = Usuario.query.order_by(Usuario.usuario).all()
    return render_template("usuarios/listar.html", usuarios=usuarios)


@bp.route("/nuevo", methods=["GET", "POST"])
@login_required
@admin_required
def crear():
    roles = Rol.query.order_by(Rol.dscRol).all()
    if request.method == "POST":
        usuario_id = request.form.get("usuario", "").strip()
        nombre = request.form.get("nombreApellido", "").strip()
        password = request.form.get("password", "")
        idRol = request.form.get("idRol")

        if not usuario_id or not nombre or not password or not idRol:
            flash("Todos los campos son obligatorios.", "danger")
        elif Usuario.query.get(usuario_id):
            flash("Ya existe un usuario con ese identificador.", "danger")
        else:
            nuevo = Usuario(usuario=usuario_id, nombreApellido=nombre, idRol=int(idRol))
            nuevo.set_password(password)
            db.session.add(nuevo)
            db.session.commit()
            flash("Usuario creado correctamente.", "success")
            return redirect(url_for("usuarios.listar"))
    return render_template("usuarios/form.html", usuario=None, roles=roles)


@bp.route("/<usuario_id>/editar", methods=["GET", "POST"])
@login_required
@admin_required
def editar(usuario_id):
    usuario = Usuario.query.get_or_404(usuario_id)
    roles = Rol.query.order_by(Rol.dscRol).all()
    if request.method == "POST":
        usuario.nombreApellido = request.form.get("nombreApellido", "").strip()
        usuario.idRol = int(request.form.get("idRol"))
        password = request.form.get("password", "")
        if password:
            usuario.set_password(password)
        db.session.commit()
        flash("Usuario actualizado correctamente.", "success")
        return redirect(url_for("usuarios.listar"))
    return render_template("usuarios/form.html", usuario=usuario, roles=roles)


@bp.route("/<usuario_id>/eliminar", methods=["POST"])
@login_required
@admin_required
def eliminar(usuario_id):
    usuario = Usuario.query.get_or_404(usuario_id)
    db.session.delete(usuario)
    db.session.commit()
    flash("Usuario eliminado.", "success")
    return redirect(url_for("usuarios.listar"))
