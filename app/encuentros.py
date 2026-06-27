from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import FORMAS, Partido, Usuario, UsuarioEncuentro

bp = Blueprint("encuentros", __name__)


def _usuario_objetivo():
    """Determina sobre que usuario se esta operando (uno mismo, o el elegido por el admin)."""
    usuario_id = request.args.get("usuario") or request.form.get("usuario")
    if usuario_id and current_user.es_admin:
        usuario = Usuario.query.get(usuario_id)
        if usuario:
            return usuario
    return current_user


@bp.route("/")
@login_required
def mis_pronosticos():
    objetivo = _usuario_objetivo()
    partidos = Partido.query.order_by(Partido.idPartido).all()
    partidos.sort(key=lambda p: (p.cerrado, -p.idPartido))

    pronosticos = {
        pe.idPartido: pe
        for pe in UsuarioEncuentro.query.filter_by(usuario=objetivo.usuario).all()
    }

    usuarios = Usuario.query.order_by(Usuario.usuario).all() if current_user.es_admin else []

    return render_template(
        "encuentros/listar.html",
        partidos=partidos,
        pronosticos=pronosticos,
        objetivo=objetivo,
        usuarios=usuarios,
        formas=FORMAS,
    )


def _es_ajax():
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


@bp.route("/<int:partido_id>/guardar", methods=["POST"])
@login_required
def guardar(partido_id):
    objetivo = _usuario_objetivo()
    partido = Partido.query.get_or_404(partido_id)

    def responder(ok, mensaje, categoria, puntos=0):
        if _es_ajax():
            return jsonify(ok=ok, mensaje=mensaje, puntos=puntos), (200 if ok else 400)
        flash(mensaje, categoria)
        return redirect(url_for("encuentros.mis_pronosticos", usuario=objetivo.usuario))

    if partido.cerrado and not current_user.es_admin:
        return responder(False, "La carga de este partido esta cerrada.", "danger")

    ganador = request.form.get("ganador", "")
    forma = request.form.get("forma", "")

    pronostico = UsuarioEncuentro.query.filter_by(
        usuario=objetivo.usuario, idPartido=partido_id
    ).first()

    if ganador == "" and forma == "":
        if pronostico is not None:
            pronostico.ganador = None
            pronostico.forma = None
            pronostico.puntos = 0
            db.session.commit()
        return responder(True, "Pronostico borrado.", "success", 0)

    if ganador not in (str(partido.idEquipo1), str(partido.idEquipo2)) or forma not in FORMAS:
        return responder(False, "Debes elegir un equipo y una forma validos.", "danger")

    if pronostico is None:
        pronostico = UsuarioEncuentro(usuario=objetivo.usuario, idPartido=partido_id)
        db.session.add(pronostico)

    pronostico.ganador = int(ganador)
    pronostico.forma = forma

    puntos = 0
    if partido.ganador is not None and pronostico.ganador == partido.ganador:
        puntos += 3
        if pronostico.forma == partido.forma:
            puntos += 2
    pronostico.puntos = puntos

    db.session.commit()
    return responder(True, "Pronostico guardado.", "success", puntos)
