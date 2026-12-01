"""Módulo de productos (inventario) — CRUD completo."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensiones import db
from ..modelos import Categoria, Producto, UnidadMedida
from ..utils import ALMACENADOR, SUPERVISOR, roles_permitidos

bp = Blueprint("productos", __name__)
ROLES = (ALMACENADOR, SUPERVISOR)


def _leer_formulario():
    """Devuelve (datos, error). Valida y convierte los campos numéricos."""
    f = request.form
    codigo = (f.get("codigo") or "").strip()
    nombre = (f.get("nombre_producto") or "").strip()
    if not codigo or not nombre or not f.get("id_categoria") or not f.get("id_unidad_medida"):
        return None, "⚠️ Completa todos los campos obligatorios"
    try:
        datos = dict(
            codigo=codigo,
            nombre_producto=nombre,
            marca=(f.get("marca") or "").strip(),
            id_categoria=int(f.get("id_categoria")),
            id_unidad_medida=int(f.get("id_unidad_medida")),
            precio_compra=float(f.get("precio_compra")),
            precio_venta=float(f.get("precio_venta")),
            stock=int(f.get("stock")),
            stock_minimo=int(f.get("stock_minimo") or 5),
            descripcion=(f.get("descripcion") or "").strip(),
        )
    except (TypeError, ValueError):
        return None, "⚠️ Revisa los precios y cantidades: deben ser números"
    if min(datos["precio_compra"], datos["precio_venta"], datos["stock"], datos["stock_minimo"]) < 0:
        return None, "⚠️ Precios y cantidades no pueden ser negativos"
    return datos, None


@bp.route("/productos", methods=["GET", "POST"])
@roles_permitidos(*ROLES)
def productos():
    if request.method == "POST":
        datos, error = _leer_formulario()
        if error:
            flash(error, "error")
            return redirect(url_for("productos.productos"))
        if Producto.query.filter_by(codigo=datos["codigo"]).first():
            flash("⚠️ Ese código de producto ya existe", "error")
            return redirect(url_for("productos.productos"))
        db.session.add(Producto(**datos))
        db.session.commit()
        flash("✅ Producto guardado correctamente", "exito")
        return redirect(url_for("productos.productos"))

    return render_template("productos.html",
                           productos=Producto.query.all(),
                           categorias=Categoria.query.all(),
                           unidades=UnidadMedida.query.all())


@bp.route("/productos/editar/<int:id_producto>", methods=["GET", "POST"])
@roles_permitidos(*ROLES)
def editar_producto(id_producto):
    producto = db.get_or_404(Producto, id_producto)

    if request.method == "POST":
        datos, error = _leer_formulario()
        if error:
            flash(error, "danger")
            return redirect(url_for("productos.editar_producto", id_producto=id_producto))
        duplicado = Producto.query.filter(Producto.codigo == datos["codigo"],
                                          Producto.id_producto != id_producto).first()
        if duplicado:
            flash("⚠️ Ya existe otro producto con ese código", "danger")
            return redirect(url_for("productos.editar_producto", id_producto=id_producto))
        for campo, valor in datos.items():
            setattr(producto, campo, valor)
        db.session.commit()
        flash("✅ Producto actualizado correctamente", "success")
        return redirect(url_for("productos.productos"))

    return render_template("editar_producto.html", producto=producto,
                           categorias=Categoria.query.all(),
                           unidades=UnidadMedida.query.all())


@bp.route("/productos/eliminar/<int:id_producto>", methods=["POST"])
@roles_permitidos(*ROLES)
def eliminar_producto(id_producto):
    producto = db.get_or_404(Producto, id_producto)
    try:
        db.session.delete(producto)
        db.session.commit()
        flash("✅ Producto eliminado", "success")
    except Exception:
        db.session.rollback()
        flash("⚠️ No se puede eliminar: el producto tiene ventas o compras registradas", "error")
    return redirect(url_for("productos.productos"))
