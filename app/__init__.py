import click
from flask import Flask

from config import Config

from app.extensions import db, login_manager


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from app.models import Usuario

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(user_id)

    from app.auth import bp as auth_bp
    from app.main import bp as main_bp
    from app.usuarios import bp as usuarios_bp
    from app.equipos import bp as equipos_bp
    from app.partidos import bp as partidos_bp
    from app.encuentros import bp as encuentros_bp
    from app.reportes import bp as reportes_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(usuarios_bp, url_prefix="/usuarios")
    app.register_blueprint(equipos_bp, url_prefix="/equipos")
    app.register_blueprint(partidos_bp, url_prefix="/partidos")
    app.register_blueprint(encuentros_bp, url_prefix="/pronosticos")
    app.register_blueprint(reportes_bp, url_prefix="/reportes")

    register_cli(app)

    return app


def register_cli(app):
    @app.cli.command("seed")
    def seed():
        """Crea las tablas y los datos iniciales (roles + usuario admin)."""
        from app.models import Rol, Usuario, ROL_ADMIN, ROL_USUARIO

        db.create_all()

        if not Rol.query.filter_by(dscRol=ROL_ADMIN).first():
            db.session.add(Rol(dscRol=ROL_ADMIN))
        if not Rol.query.filter_by(dscRol=ROL_USUARIO).first():
            db.session.add(Rol(dscRol=ROL_USUARIO))
        db.session.commit()

        if not Usuario.query.get("admin"):
            rol_admin = Rol.query.filter_by(dscRol=ROL_ADMIN).first()
            admin = Usuario(usuario="admin", nombreApellido="Administrador", idRol=rol_admin.idRol)
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()
            click.echo("Usuario admin creado (usuario=admin, password=admin123)")
        else:
            click.echo("Datos iniciales ya existian, no se modifico nada.")
