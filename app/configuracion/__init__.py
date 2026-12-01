"""Configuración de la empresa, cambio de contraseña y bloqueo del sistema."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensiones import db
from ..modelos import ConfiguracionSistema, Usuario
from ..utils import login_requerido, roles_permitidos

bp = Blueprint("configuracion", __name__)


@bp.route("/configuracion")
@roles_permitidos()
def configuracion():
    return render_template("configuracion.html", config=ConfiguracionSistema.obtener_config())


@bp.route("/configuracion/guardar_empresa", methods=["POST"])
@roles_permitidos()
def guardar_empresa():
    config = ConfiguracionSistema.obtener_config()
    nombre = request.form.get("nombre_empresa", "ConstruyeBien").strip()
    correo = request.form.get("correo", "").strip()

    if not nombre:
        flash("⚠️ El nombre de la empresa es obligatorio", "danger")
        return redirect(url_for("configuracion.configuracion"))
    if correo and "@" not in correo:
        flash("⚠️ Ingresa un correo electrónico válido", "danger")
        return redirect(url_for("configuracion.configuracion"))

    config.nombre_empresa = nombre
    config.direccion = request.form.get("direccion", "").strip()
    config.telefono = request.form.get("telefono", "").strip()
    config.correo = correo
    config.moneda = request.form.get("moneda", "Bs").strip()
    db.session.commit()
    flash("✅ Datos de la empresa guardados correctamente", "success")
    return redirect(url_for("configuracion.configuracion"))


@bp.route("/configuracion/cambiar_clave", methods=["POST"])
@login_requerido
def cambiar_clave():
    actual = request.form.get("clave_actual", "").strip()
    nueva = request.form.get("nueva_clave", "").strip()
    confirmar = request.form.get("confirmar_clave", "").strip()

    usuario = db.session.get(Usuario, session.get("usuario_id"))
    if not usuario:
        session.clear()
        flash("❌ Sesión inválida. Inicia sesión nuevamente", "danger")
        return redirect(url_for("auth.login"))

    destino = url_for("configuracion.configuracion")
    if not actual:
        flash("⚠️ Ingresa tu contraseña actual", "danger")
    elif not check_password_hash(usuario.contraseña_usuario, actual):
        flash("⚠️ La contraseña actual es incorrecta", "danger")
    elif not nueva:
        flash("⚠️ Ingresa tu nueva contraseña", "danger")
    elif len(nueva) < 6:
        flash("⚠️ La contraseña debe tener al menos 6 caracteres", "danger")
    elif nueva != confirmar:
        flash("⚠️ Las nuevas contraseñas no coinciden", "danger")
    elif check_password_hash(usuario.contraseña_usuario, nueva):
        flash("⚠️ La nueva contraseña debe ser diferente a la actual", "danger")
    else:
        usuario.contraseña_usuario = generate_password_hash(nueva)
        db.session.commit()
        flash("✅ Contraseña actualizada correctamente", "success")
    return redirect(destino)


@bp.route("/configuracion/bloquear_sistema", methods=["POST"])
@roles_permitidos()
def bloquear_sistema():
    config = ConfiguracionSistema.obtener_config()
    if not config.bloqueo_sistema:
        config.bloqueo_sistema = True
        config.mantenimiento_texto = request.form.get(
            "mensaje_mantenimiento", config.mantenimiento_texto).strip()
        flash("🔒 Sistema BLOQUEADO. Los usuarios ya no pueden acceder", "warning")
    else:
        config.bloqueo_sistema = False
        flash("🔓 Sistema DESBLOQUEADO. Todos los usuarios pueden acceder", "success")
    db.session.commit()
    return redirect(url_for("configuracion.configuracion"))
