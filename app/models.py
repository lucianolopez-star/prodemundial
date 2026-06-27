from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db

FASES = ["16avos", "8vos", "4tos", "Semifinal", "Final"]
FORMAS = ["90", "Alargue", "Penales"]
ROL_ADMIN = "Administrador"
ROL_USUARIO = "Usuario"


class Rol(db.Model):
    __tablename__ = "Roles"

    idRol = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dscRol = db.Column(db.String(50), nullable=False, unique=True)

    usuarios = db.relationship("Usuario", back_populates="rol")

    def __repr__(self):
        return self.dscRol


class Usuario(UserMixin, db.Model):
    __tablename__ = "Usuarios"

    usuario = db.Column(db.String(50), primary_key=True)
    nombreApellido = db.Column(db.String(120), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    idRol = db.Column(db.Integer, db.ForeignKey("Roles.idRol"), nullable=False)

    rol = db.relationship("Rol", back_populates="usuarios")
    pronosticos = db.relationship(
        "UsuarioEncuentro", back_populates="usuario_rel", cascade="all, delete-orphan"
    )

    def get_id(self):
        return self.usuario

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password, raw_password)

    @property
    def es_admin(self):
        return self.rol is not None and self.rol.dscRol == ROL_ADMIN


class Equipo(db.Model):
    __tablename__ = "Equipos"

    idEquipo = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dscEquipo = db.Column(db.String(100), nullable=False, unique=True)
    imagen = db.Column(db.String(255))


class Partido(db.Model):
    __tablename__ = "Partidos"

    idPartido = db.Column(db.Integer, primary_key=True, autoincrement=True)
    idEquipo1 = db.Column(db.Integer, db.ForeignKey("Equipos.idEquipo"), nullable=False)
    idEquipo2 = db.Column(db.Integer, db.ForeignKey("Equipos.idEquipo"), nullable=False)
    fase = db.Column(db.String(20), nullable=False)
    ganador = db.Column(db.Integer, db.ForeignKey("Equipos.idEquipo"), nullable=True)
    forma = db.Column(db.String(20), nullable=True)
    cerrado = db.Column(db.Boolean, nullable=False, default=False)

    equipo1 = db.relationship("Equipo", foreign_keys=[idEquipo1])
    equipo2 = db.relationship("Equipo", foreign_keys=[idEquipo2])
    equipo_ganador = db.relationship("Equipo", foreign_keys=[ganador])

    @property
    def jugado(self):
        return self.ganador is not None


class UsuarioEncuentro(db.Model):
    __tablename__ = "UsuariosEncuentros"

    usuario = db.Column(db.String(50), db.ForeignKey("Usuarios.usuario"), primary_key=True)
    idPartido = db.Column(db.Integer, db.ForeignKey("Partidos.idPartido"), primary_key=True)
    ganador = db.Column(db.Integer, db.ForeignKey("Equipos.idEquipo"), nullable=True)
    forma = db.Column(db.String(20), nullable=True)
    puntos = db.Column(db.Integer, nullable=False, default=0)

    usuario_rel = db.relationship("Usuario", back_populates="pronosticos")
    partido = db.relationship("Partido")
    equipo_ganador = db.relationship("Equipo", foreign_keys=[ganador])


def recalcular_puntos(partido: Partido):
    """Recalcula los puntos de todos los pronosticos de un partido segun el resultado real."""
    pronosticos = UsuarioEncuentro.query.filter_by(idPartido=partido.idPartido).all()
    for p in pronosticos:
        puntos = 0
        if partido.ganador is not None and p.ganador == partido.ganador:
            puntos += 3
            if p.forma and partido.forma and p.forma == partido.forma:
                puntos += 2
        p.puntos = puntos
    db.session.commit()
