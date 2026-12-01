"""Autenticación: login, logout y bloqueo del sistema."""
from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash

from ..extensiones import db
from ..modelos import ConfiguracionSistema, Rol, Usuario

bp = Blueprint("auth", __name__)

# Endpoints accesibles aunque el sistema esté bloqueado
ENDPOINTS_LIBRES = {"auth.login", "auth.logout", "auth.desbloquear_sistema", "static"}


@bp.before_app_request
def verificar_bloqueo_sistema():
    if request.endpoint is None or request.endpoint in ENDPOINTS_LIBRES:
        return None
    config = ConfiguracionSistema.obtener_config()
    if config.bloqueo_sistema:
        # El administrador principal (id 1) puede seguir trabajando
        if session.get("usuario_id") == 1:
            return None
        return render_template("mantenimiento.html", mensaje=config.mantenimiento_texto)
    return None


@bp.route("/")
def inicio():
    if "usuario_id" in session:
        return redirect(url_for("dashboard.menu"))
    return redirect(url_for("auth.login"))


@bp.route("/inicio_sesion")
def inicio_sesion():
    return redirect(url_for("auth.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if ConfiguracionSistema.obtener_config().bloqueo_sistema:
        return redirect(url_for("auth.desbloquear_sistema"))

    if request.method == "POST":
        correo = request.form.get("correo", "").strip()
        contraseña = request.form.get("contraseña", "").strip()

        if not correo or not contraseña:
            flash("⚠️ Por favor completa todos los campos", "danger")
            return render_template("login.html")

        usuario = Usuario.query.filter_by(correo_usuario=correo).first()

        if usuario and check_password_hash(usuario.contraseña_usuario, contraseña):
            if not usuario.activo:
                flash("❌ Este usuario está desactivado. Contacte al administrador", "danger")
                return render_template("login.html")

            session.clear()
            session["usuario_id"] = usuario.id_usuario
            session["usuario_nombre"] = f"{usuario.nombre_usuario} {usuario.apellidos_usuario}"
            session["rol_id"] = usuario.id_rol
            session["rol_nombre"] = usuario.rol.nombre_rol
            flash(f'✅ Bienvenido, {session["usuario_nombre"]}', "success")
            return redirect(url_for("dashboard.menu"))

        flash("❌ Correo o contraseña incorrectos", "danger")

    return render_template("login.html")


@bp.route("/logout")
@bp.route("/cerrar_sesion")
def logout():
    session.clear()
    flash("Has cerrado sesión correctamente", "info")
    return redirect(url_for("auth.login"))


@bp.route("/desbloquear_sistema", methods=["GET", "POST"])
def desbloquear_sistema():
    config = ConfiguracionSistema.obtener_config()
    if not config.bloqueo_sistema:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        clave_admin = request.form.get("clave_admin", "").strip()
        admin = (Usuario.query.join(Rol)
                 .filter(Rol.nombre_rol == "Administrador")
                 .order_by(Usuario.id_usuario).first())
        if admin and check_password_hash(admin.contraseña_usuario, clave_admin):
            config.bloqueo_sistema = False
            db.session.commit()
            flash("✅ Sistema desbloqueado correctamente", "success")
            return redirect(url_for("auth.login"))
        flash("❌ Contraseña de administrador incorrecta", "danger")

    return render_template("desbloquear.html", config=config)
