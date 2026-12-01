"""Decoradores de autenticación y autorización por rol."""
from functools import wraps

from flask import flash, redirect, session, url_for

ADMIN = "Administrador"
CAJERO = "Cajero"
ALMACENADOR = "Almacenador"
SUPERVISOR = "Supervisor"


def login_requerido(f):
    """Exige haber iniciado sesión."""
    @wraps(f)
    def decorador(*args, **kwargs):
        if "usuario_id" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorador


def roles_permitidos(*roles):
    """Exige sesión iniciada Y que el rol del usuario esté en `roles`.
    El Administrador siempre tiene acceso."""
    permitidos = {r.lower() for r in roles} | {ADMIN.lower()}

    def envoltura(f):
        @wraps(f)
        def decorador(*args, **kwargs):
            if "usuario_id" not in session:
                return redirect(url_for("auth.login"))
            rol = str(session.get("rol_nombre", "")).strip().lower()
            if rol not in permitidos:
                flash("⚠️ No tienes permiso para acceder a esta sección", "warning")
                return redirect(url_for("dashboard.menu"))
            return f(*args, **kwargs)
        return decorador
    return envoltura


def es_admin():
    return str(session.get("rol_nombre", "")).strip().lower() == ADMIN.lower()
