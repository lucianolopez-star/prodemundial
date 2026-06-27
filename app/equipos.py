from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy.exc import IntegrityError

from app.decorators import admin_required
from app.extensions import db
from app.models import Equipo

bp = Blueprint("equipos", __name__)


@bp.route("/")
@login_required
@admin_required
def listar():
    equipos = Equipo.query.order_by(Equipo.dscEquipo).all()
    return render_template("equipos/listar.html", equipos=equipos)


@bp.route("/nuevo", methods=["GET", "POST"])
@login_required
@admin_required
def crear():
    if request.method == "POST":
        dsc = request.form.get("dscEquipo", "").strip()
        imagen = request.form.get("imagen", "").strip()
        if not dsc:
            flash("El nombre del equipo es obligatorio.", "danger")
        else:
            db.session.add(Equipo(dscEquipo=dsc, imagen=imagen or None))
            db.session.commit()
            flash("Equipo creado correctamente.", "success")
            return redirect(url_for("equipos.listar"))
    return render_template("equipos/form.html", equipo=None)


@bp.route("/<int:equipo_id>/editar", methods=["GET", "POST"])
@login_required
@admin_required
def editar(equipo_id):
    equipo = Equipo.query.get_or_404(equipo_id)
    if request.method == "POST":
        equipo.dscEquipo = request.form.get("dscEquipo", "").strip()
        equipo.imagen = request.form.get("imagen", "").strip() or None
        db.session.commit()
        flash("Equipo actualizado correctamente.", "success")
        return redirect(url_for("equipos.listar"))
    return render_template("equipos/form.html", equipo=equipo)


@bp.route("/<int:equipo_id>/eliminar", methods=["POST"])
@login_required
@admin_required
def eliminar(equipo_id):
    equipo = Equipo.query.get_or_404(equipo_id)
    db.session.delete(equipo)
    try:
        db.session.commit()
        flash("Equipo eliminado.", "success")
    except IntegrityError:
        db.session.rollback()
        flash("No se puede eliminar: el equipo tiene partidos asociados.", "danger")
    return redirect(url_for("equipos.listar"))
