from flask import Blueprint, render_template
from flask_login import login_required

from app.decorators import admin_required
from app.extensions import db
from app.models import FASES, Partido, Usuario, UsuarioEncuentro

bp = Blueprint("reportes", __name__)


@bp.route("/usuarios-partidos")
@login_required
@admin_required
def usuarios_partidos():
    usuarios = Usuario.query.order_by(Usuario.usuario).all()
    partidos = Partido.query.order_by(Partido.idPartido).all()
    orden_fase = {f: i for i, f in enumerate(FASES)}
    partidos.sort(key=lambda p: (orden_fase.get(p.fase, 99), p.idPartido))

    pronosticos = {
        (pe.usuario, pe.idPartido): pe for pe in UsuarioEncuentro.query.all()
    }

    return render_template(
        "reportes/usuarios_partidos.html",
        usuarios=usuarios,
        partidos=partidos,
        pronosticos=pronosticos,
    )


@bp.route("/posiciones")
@login_required
def posiciones():
    resultados = (
        db.session.query(
            Usuario.usuario,
            Usuario.nombreApellido,
            db.func.coalesce(db.func.sum(UsuarioEncuentro.puntos), 0).label("total"),
        )
        .outerjoin(UsuarioEncuentro, UsuarioEncuentro.usuario == Usuario.usuario)
        .group_by(Usuario.usuario, Usuario.nombreApellido)
        .order_by(db.desc("total"))
        .all()
    )
    return render_template("reportes/posiciones.html", resultados=resultados)
