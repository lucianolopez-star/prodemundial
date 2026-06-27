from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app.decorators import admin_required
from app.extensions import db
from app.models import FASES, FORMAS, Equipo, Partido, recalcular_puntos

bp = Blueprint("partidos", __name__)


@bp.route("/")
@login_required
@admin_required
def listar():
    partidos = Partido.query.order_by(Partido.idPartido).all()
    return render_template("partidos/listar.html", partidos=partidos)


@bp.route("/nuevo", methods=["GET", "POST"])
@login_required
@admin_required
def crear():
    equipos = Equipo.query.order_by(Equipo.dscEquipo).all()
    if request.method == "POST":
        idEquipo1 = request.form.get("idEquipo1")
        idEquipo2 = request.form.get("idEquipo2")
        fase = request.form.get("fase")
        if not idEquipo1 or not idEquipo2 or idEquipo1 == idEquipo2:
            flash("Selecciona dos equipos distintos.", "danger")
        elif fase not in FASES:
            flash("Fase invalida.", "danger")
        else:
            db.session.add(
                Partido(idEquipo1=int(idEquipo1), idEquipo2=int(idEquipo2), fase=fase)
            )
            db.session.commit()
            flash("Partido creado correctamente.", "success")
            return redirect(url_for("partidos.listar"))
    return render_template("partidos/form.html", partido=None, equipos=equipos, fases=FASES)


@bp.route("/<int:partido_id>/editar", methods=["GET", "POST"])
@login_required
@admin_required
def editar(partido_id):
    partido = Partido.query.get_or_404(partido_id)
    equipos = Equipo.query.order_by(Equipo.dscEquipo).all()
    if request.method == "POST":
        idEquipo1 = request.form.get("idEquipo1")
        idEquipo2 = request.form.get("idEquipo2")
        fase = request.form.get("fase")
        if not idEquipo1 or not idEquipo2 or idEquipo1 == idEquipo2:
            flash("Selecciona dos equipos distintos.", "danger")
        elif fase not in FASES:
            flash("Fase invalida.", "danger")
        else:
            partido.idEquipo1 = int(idEquipo1)
            partido.idEquipo2 = int(idEquipo2)
            partido.fase = fase
            db.session.commit()
            flash("Partido actualizado correctamente.", "success")
            return redirect(url_for("partidos.listar"))
    return render_template("partidos/form.html", partido=partido, equipos=equipos, fases=FASES)


@bp.route("/<int:partido_id>/resultado", methods=["GET", "POST"])
@login_required
@admin_required
def resultado(partido_id):
    partido = Partido.query.get_or_404(partido_id)
    if request.method == "POST":
        ganador = request.form.get("ganador", "")
        forma = request.form.get("forma", "")

        if ganador == "" and forma == "":
            partido.ganador = None
            partido.forma = None
            db.session.commit()
            recalcular_puntos(partido)
            flash("Resultado borrado.", "success")
            return redirect(url_for("partidos.listar"))

        if ganador not in (str(partido.idEquipo1), str(partido.idEquipo2)):
            flash("El ganador debe ser uno de los dos equipos del partido.", "danger")
        elif forma not in FORMAS:
            flash("Forma invalida.", "danger")
        else:
            partido.ganador = int(ganador)
            partido.forma = forma
            partido.cerrado = True
            db.session.commit()
            recalcular_puntos(partido)
            flash("Resultado cargado y puntos recalculados.", "success")
            return redirect(url_for("partidos.listar"))
    return render_template("partidos/resultado.html", partido=partido, formas=FORMAS)


@bp.route("/<int:partido_id>/toggle-cerrado", methods=["POST"])
@login_required
@admin_required
def toggle_cerrado(partido_id):
    partido = Partido.query.get_or_404(partido_id)
    partido.cerrado = not partido.cerrado
    db.session.commit()
    flash("Estado de carga actualizado.", "success")
    return redirect(url_for("partidos.listar"))


@bp.route("/<int:partido_id>/eliminar", methods=["POST"])
@login_required
@admin_required
def eliminar(partido_id):
    partido = Partido.query.get_or_404(partido_id)
    db.session.delete(partido)
    db.session.commit()
    flash("Partido eliminado.", "success")
    return redirect(url_for("partidos.listar"))
