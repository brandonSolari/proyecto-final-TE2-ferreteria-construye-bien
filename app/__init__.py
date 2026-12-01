"""Application Factory de la Ferretería Construye Bien."""
import os

from flask import Flask

from config import Config

from .extensiones import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Carpeta de la base de datos SQLite (solo local)
    os.makedirs(os.path.join(app.root_path, "..", "base_datos"), exist_ok=True)

    # 1) Extensiones
    db.init_app(app)

    # 2) Blueprints (un módulo = un blueprint)
    from .auth import bp as auth_bp
    from .compras import bp as compras_bp
    from .configuracion import bp as configuracion_bp
    from .dashboard import bp as dashboard_bp
    from .productos import bp as productos_bp
    from .proveedores import bp as proveedores_bp
    from .reportes import bp as reportes_bp
    from .usuarios import bp as usuarios_bp
    from .ventas import bp as ventas_bp

    for bp in (auth_bp, dashboard_bp, productos_bp, proveedores_bp,
               compras_bp, ventas_bp, reportes_bp, usuarios_bp, configuracion_bp):
        app.register_blueprint(bp)

    # 3) Tablas y datos iniciales
    with app.app_context():
        from . import modelos  # noqa: F401  (registra los modelos)
        from .semilla import cargar_datos_iniciales
        db.create_all()
        cargar_datos_iniciales(app)

    return app
