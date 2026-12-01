"""Módulo de proveedores — CRUD completo."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensiones import db
from ..modelos import Proveedor
from ..utils import ALMACENADOR, SUPERVISOR, roles_permitidos

bp = Blueprint("proveedores", __name__)
ROLES = (ALMACENADOR, SUPERVISOR)


@bp.route("/proveedores", methods=["GET", "POST"])
@roles_permitidos(*ROLES)
def proveedores():
    if request.method == "POST":
        nit = (request.form.get("nit") or "").strip()
        nombre = (request.form.get("nombre") or "").strip()
        if not nit or not nombre:
            flash("⚠️ NIT y nombre son obligatorios", "danger")
            return redirect(url_for("proveedores.proveedores"))
        if Proveedor.query.filter_by(nit_proveedor=nit).first():
            flash("⚠️ Ese NIT ya está registrado", "danger")
            return redirect(url_for("proveedores.proveedores"))

        db.session.add(Proveedor(
            nit_proveedor=nit,
            nombre_proveedor=nombre,
            tipo_proveedor=request.form.get("tipo"),
            telefono_proveedor=request.form.get("telefono"),
            direccion_proveedor=request.form.get("direccion"),
        ))
        db.session.commit()
        flash("✅ Proveedor guardado correctamente", "success")
        return redirect(url_for("proveedores.proveedores"))

    return render_template("proveedores.html", proveedores=Proveedor.query.all())


@bp.route("/proveedores/editar/<int:id_proveedor>", methods=["GET", "POST"])
@roles_permitidos(*ROLES)
def editar_proveedor(id_proveedor):
    proveedor = db.get_or_404(Proveedor, id_proveedor)

    if request.method == "POST":
        nit = (request.form.get("nit") or "").strip()
        duplicado = Proveedor.query.filter(Proveedor.nit_proveedor == nit,
                                           Proveedor.id_proveedor != id_proveedor).first()
        if duplicado:
            flash("⚠️ Ese NIT ya pertenece a otro proveedor", "danger")
            return redirect(url_for("proveedores.editar_proveedor", id_proveedor=id_proveedor))
        proveedor.nit_proveedor = nit
        proveedor.nombre_proveedor = request.form.get("nombre")
        proveedor.tipo_proveedor = request.form.get("tipo")
        proveedor.telefono_proveedor = request.form.get("telefono")
        proveedor.direccion_proveedor = request.form.get("direccion")
        db.session.commit()
        flash("✅ Proveedor actualizado correctamente", "success")
        return redirect(url_for("proveedores.proveedores"))

    return render_template("editar_proveedor.html", proveedor=proveedor)


@bp.route("/proveedores/eliminar/<int:id_proveedor>", methods=["POST"])
@roles_permitidos(*ROLES)
def eliminar_proveedor(id_proveedor):
    proveedor = db.get_or_404(Proveedor, id_proveedor)
    try:
        db.session.delete(proveedor)
        db.session.commit()
        flash("✅ Proveedor eliminado correctamente", "success")
    except Exception:
        db.session.rollback()
        flash("⚠️ No se puede eliminar: el proveedor tiene pedidos registrados", "danger")
    return redirect(url_for("proveedores.proveedores"))
