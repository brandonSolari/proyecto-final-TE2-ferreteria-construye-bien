"""Módulo de compras y pedidos a proveedores."""
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensiones import db
from ..modelos import DetallePedido, Pedido, Producto, Proveedor
from ..utils import ALMACENADOR, SUPERVISOR, roles_permitidos

bp = Blueprint("compras", __name__)
ROLES = (ALMACENADOR, SUPERVISOR)


def _ingresar_stock(pedido):
    """Suma al inventario lo recibido en un pedido. Devuelve cuántos productos tocó."""
    actualizados = 0
    for detalle in pedido.detalles:
        producto = db.session.get(Producto, detalle.id_producto)
        if producto and detalle.cantidad > 0:
            producto.stock += int(detalle.cantidad)
            producto.precio_compra = float(detalle.precio_compra)
            actualizados += 1
    return actualizados


@bp.route("/compras", methods=["GET", "POST"])
@roles_permitidos(*ROLES)
def compras():
    proveedores = Proveedor.query.all()
    productos = Producto.query.all()

    if request.method == "POST":
        id_proveedor = request.form.get("id_proveedor")
        fecha_pedido = request.form.get("fecha_pedido")
        estado_pedido = request.form.get("estado_pedido", "Pendiente")
        if estado_pedido not in ("Pendiente", "Recibido"):
            estado_pedido = "Pendiente"

        ids_producto = request.form.getlist("id_producto[]")
        cantidades = request.form.getlist("cantidad[]")
        precios = request.form.getlist("precio_compra[]")

        def volver(msg):
            flash(msg, "error")
            return render_template("compras.html", proveedores=proveedores, productos=productos,
                                   pedidos=Pedido.query.order_by(Pedido.id_pedido.desc()).all())

        if not id_proveedor or not fecha_pedido:
            return volver("⚠️ Completa los datos del pedido")

        # Validar y juntar las líneas ANTES de guardar nada
        lineas = []
        for ip, cant, prec in zip(ids_producto, cantidades, precios):
            if not ip or not cant or not prec:
                continue
            try:
                cantidad, precio = int(cant), float(prec)
            except ValueError:
                return volver("⚠️ Valores inválidos en el detalle")
            if cantidad <= 0 or precio <= 0:
                return volver("⚠️ Cantidad y precio deben ser mayores a 0")
            lineas.append((int(ip), cantidad, precio))
        if not lineas:
            return volver("⚠️ Agrega al menos un producto al pedido")

        try:
            fecha = datetime.strptime(fecha_pedido, "%Y-%m-%d")
        except ValueError:
            return volver("⚠️ Fecha inválida")

        pedido = Pedido(id_proveedor=int(id_proveedor), fecha_pedido=fecha,
                        estado_pedido=estado_pedido,
                        total_pedido=sum(c * p for _, c, p in lineas))
        db.session.add(pedido)
        db.session.flush()
        for id_prod, cantidad, precio in lineas:
            db.session.add(DetallePedido(id_pedido=pedido.id_pedido, id_producto=id_prod,
                                         cantidad=cantidad, precio_compra=precio))
        db.session.flush()

        if estado_pedido == "Recibido":
            db.session.refresh(pedido)
            n = _ingresar_stock(pedido)
            flash(f"✅ Pedido #{pedido.id_pedido} RECIBIDO | Stock actualizado: {n} productos | "
                  f"Total: Bs {pedido.total_pedido:.2f}", "success")
        else:
            flash(f"✅ Pedido #{pedido.id_pedido} guardado como PENDIENTE | "
                  f"Total: Bs {pedido.total_pedido:.2f}", "success")
        db.session.commit()
        return redirect(url_for("compras.compras"))

    pedidos = Pedido.query.order_by(Pedido.id_pedido.desc()).all()
    return render_template("compras.html", proveedores=proveedores, productos=productos, pedidos=pedidos)


@bp.route("/compras/recibir/<int:id_pedido>", methods=["POST"])
@roles_permitidos(*ROLES)
def recibir_pedido(id_pedido):
    pedido = db.get_or_404(Pedido, id_pedido)
    if pedido.estado_pedido != "Pendiente":
        flash("⚠️ Este pedido ya fue procesado", "warning")
        return redirect(url_for("compras.compras"))

    n = _ingresar_stock(pedido)
    pedido.estado_pedido = "Recibido"
    db.session.commit()
    flash(f"✅ Pedido #{pedido.id_pedido} RECIBIDO. {n} productos actualizados.", "success")
    return redirect(url_for("compras.compras"))


@bp.route("/compras/eliminar/<int:id_pedido>", methods=["POST"])
@roles_permitidos(*ROLES)
def eliminar_pedido(id_pedido):
    pedido = db.get_or_404(Pedido, id_pedido)

    if pedido.estado_pedido == "Recibido":
        # Se revierte el ingreso de stock antes de borrar
        for detalle in pedido.detalles:
            producto = db.session.get(Producto, detalle.id_producto)
            if producto and detalle.cantidad > 0:
                producto.stock = max(0, producto.stock - int(detalle.cantidad))
        flash("⚠️ Pedido Recibido eliminado. Se descontó su cantidad del stock.", "warning")
    else:
        flash("✅ Pedido eliminado correctamente", "success")

    db.session.delete(pedido)  # los detalles se borran por cascade
    db.session.commit()
    return redirect(url_for("compras.compras"))
