"""Gestión de usuarios y roles (solo Administrador)."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash

from ..extensiones import db
from ..modelos import Rol, Usuario
from ..utils import roles_permitidos

bp = Blueprint("usuarios", __name__)


@bp.route("/usuarios")
@roles_permitidos()  # sin roles extra = solo Administrador
def usuarios():
    return render_template("usuarios.html", usuarios=Usuario.query.all(), roles=Rol.query.all())


@bp.route("/usuarios/guardar", methods=["POST"])
@roles_permitidos()
def usuarios_guardar():
    f = request.form
    id_usuario = f.get("id_usuario")
    nombre = (f.get("nombre_usuario") or "").strip()
    apellidos = (f.get("apellidos_usuario") or "").strip()
    correo = (f.get("correo_usuario") or "").strip()
    contraseña = f.get("contraseña") or ""
    try:
        id_rol = int(f.get("id_rol"))
    except (TypeError, ValueError):
        flash("⚠️ Selecciona un rol", "danger")
        return redirect(url_for("usuarios.usuarios"))

    if not nombre or not apellidos or not correo:
        flash("⚠️ Completa nombre, apellidos y correo", "danger")
        return redirect(url_for("usuarios.usuarios"))

    if id_usuario:
        usuario = db.session.get(Usuario, int(id_usuario))
        if not usuario:
            flash("⚠️ Usuario no encontrado", "danger")
            return redirect(url_for("usuarios.usuarios"))
        otro = Usuario.query.filter(Usuario.correo_usuario == correo,
                                    Usuario.id_usuario != usuario.id_usuario).first()
        if otro:
            flash("⚠️ Ese correo ya pertenece a otro usuario", "danger")
            return redirect(url_for("usuarios.usuarios"))
        usuario.nombre_usuario, usuario.apellidos_usuario = nombre, apellidos
        usuario.correo_usuario, usuario.id_rol = correo, id_rol
        if contraseña:
            usuario.contraseña_usuario = generate_password_hash(contraseña)
        flash("✅ Usuario actualizado correctamente", "exito")
    else:
        if Usuario.query.filter_by(correo_usuario=correo).first():
            flash("⚠️ Este correo ya está registrado", "danger")
            return redirect(url_for("usuarios.usuarios"))
        if len(contraseña) < 6:
            flash("⚠️ La contraseña debe tener al menos 6 caracteres", "danger")
            return redirect(url_for("usuarios.usuarios"))
        db.session.add(Usuario(nombre_usuario=nombre, apellidos_usuario=apellidos,
                               correo_usuario=correo, id_rol=id_rol,
                               contraseña_usuario=generate_password_hash(contraseña)))
        flash("✅ Usuario agregado correctamente", "exito")

    db.session.commit()
    return redirect(url_for("usuarios.usuarios"))


@bp.route("/usuarios/desactivar/<int:id_usuario>", methods=["POST"])
@roles_permitidos()
def desactivar_usuario(id_usuario):
    if id_usuario == session.get("usuario_id"):
        flash("⚠️ No puedes desactivar tu propio usuario", "error")
        return redirect(url_for("usuarios.usuarios"))
    usuario = db.get_or_404(Usuario, id_usuario)
    usuario.activo = False
    db.session.commit()
    flash(f"✅ Usuario {usuario.nombre_usuario} {usuario.apellidos_usuario} desactivado. "
          "Ya no puede ingresar al sistema.", "success")
    return redirect(url_for("usuarios.usuarios"))


@bp.route("/usuarios/activar/<int:id_usuario>", methods=["POST"])
@roles_permitidos()
def activar_usuario(id_usuario):
    usuario = db.get_or_404(Usuario, id_usuario)
    usuario.activo = True
    db.session.commit()
    flash(f"✅ Usuario {usuario.nombre_usuario} {usuario.apellidos_usuario} activado correctamente", "success")
    return redirect(url_for("usuarios.usuarios"))


@bp.route("/usuarios/eliminar/<int:id>", methods=["POST"])
@roles_permitidos()
def usuarios_eliminar(id):
    if id == session.get("usuario_id"):
        flash("⚠️ No puedes eliminar tu propio usuario", "danger")
        return redirect(url_for("usuarios.usuarios"))
    usuario = db.session.get(Usuario, id)
    if not usuario:
        flash("⚠️ Usuario no encontrado", "danger")
        return redirect(url_for("usuarios.usuarios"))
    try:
        db.session.delete(usuario)
        db.session.commit()
        flash("✅ Usuario eliminado correctamente", "success")
    except Exception:
        db.session.rollback()
        flash("⚠️ No se puede eliminar: tiene ventas registradas. Mejor desactívalo.", "danger")
    return redirect(url_for("usuarios.usuarios"))
