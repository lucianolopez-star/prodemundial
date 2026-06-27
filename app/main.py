from flask import Blueprint, render_template

from app.models import Partido, FASES

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    partidos = Partido.query.order_by(Partido.idPartido).all()
    orden_fase = {f: i for i, f in enumerate(FASES)}
    partidos.sort(key=lambda p: (orden_fase.get(p.fase, 99), p.idPartido))
    return render_template("index.html", partidos=partidos)
