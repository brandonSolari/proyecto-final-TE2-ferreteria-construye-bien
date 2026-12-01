"""Configuración de la aplicación.

Los valores sensibles se leen de variables de entorno (en Render se
configuran en el panel "Environment"). Los valores por defecto sirven
solo para desarrollo local.
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def _url_base_de_datos():
    """Usa PostgreSQL si existe DATABASE_URL (Render); si no, SQLite local."""
    url = os.environ.get("DATABASE_URL")
    if url:
        # Render entrega 'postgres://', SQLAlchemy 2 exige 'postgresql://'
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        return url
    return "sqlite:///" + os.path.join(BASE_DIR, "base_datos", "ferreteria.db")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-solo-para-desarrollo-cambiar-en-produccion")
    SQLALCHEMY_DATABASE_URI = _url_base_de_datos()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Usuario administrador que se crea SOLO si la base de datos está vacía
    ADMIN_NOMBRE = os.environ.get("ADMIN_NOMBRE", "ZIBEON")
    ADMIN_APELLIDOS = os.environ.get("ADMIN_APELLIDOS", "MAMANI GUTIERREZ")
    ADMIN_CORREO = os.environ.get("ADMIN_CORREO", "ziber@admin.com")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "ziber123")


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "test"
