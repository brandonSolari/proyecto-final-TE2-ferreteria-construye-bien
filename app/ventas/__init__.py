"""Módulo de ventas (punto de venta) y comprobante."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..extensiones import db
from ..modelos import Cliente, DetalleVenta, Producto, Venta
from ..utils import CAJERO, SUPERVISOR, roles_permitidos

bp = Blueprint("ventas", __name__)
ROLES = (CAJERO, SUPERVISOR)


def _productos_disponibles():
    return [{"id_producto": p.id_producto, "nombre_producto": p.nombre_producto,
             "precio_venta": p.precio_venta, "stock": p.stock}
            for p in Producto.query.filter(Producto.stock > 0).all()]


def _pantalla(productos_json):
    return render_template("ventas.html",
                           ventas=Venta.query.order_by(Venta.id_venta.desc()).all(),
                           productos=productos_json)


@bp.route("/ventas", methods=["GET", "POST"])
@roles_permitidos(*ROLES)
def ventas():
    productos_json = _productos_disponibles()

    if request.method == "POST":
        ci_cliente = (request.form.get("ci_cliente") or "").strip()
        nombre_cliente = (request.form.get("nombre_cliente") or "").strip()
        ids_producto = request.form.getlist("id_producto[]")
        cantidades = request.form.getlist("cantidad[]")

        if not ci_cliente or not nombre_cliente:
            flash("⚠️ Ingresa el CI/NIT y el nombre del cliente", "error")
            return _pantalla(productos_json)

        # Validar todas las líneas ANTES de tocar la base de datos
        lineas = []
        for ip, cant in zip(ids_producto, cantidades):
            if not ip or not cant:
                continue
            try:
                id_prod, cantidad = int(ip), int(cant)
            except ValueError:
                flash("⚠️ Valores inválidos en el detalle", "error")
                return _pantalla(productos_json)
            if cantidad <= 0:
                continue
            producto = db.session.get(Producto, id_prod)
            if not producto:
                flash("⚠️ Producto no encontrado", "error")
                return _pantalla(productos_json)
            if producto.stock < cantidad:
                flash(f"⚠️ Stock insuficiente para {producto.nombre_producto}. "
                      f"Disponible: {producto.stock}", "error")
                return _pantalla(productos_json)
            lineas.append((producto, cantidad))

        if not lineas:
            flash("⚠️ Debes agregar al menos un producto", "error")
            return _pantalla(productos_json)

        cliente = Cliente.query.filter_by(ci_cliente=ci_cliente).first()
        if not cliente:
            cliente = Cliente(ci_cliente=ci_cliente, nombre_cliente=nombre_cliente)
            db.session.add(cliente)
            db.session.flush()

        ultima = Venta.query.order_by(Venta.id_venta.desc()).first()
        numero = f"COMP-{(ultima.id_venta + 1) if ultima else 1:06d}"

        venta = Venta(num_comprobante=numero, id_cliente=cliente.id_cliente,
                      id_usuario=session["usuario_id"], total_venta=0)
        db.session.add(venta)
        db.session.flush()

        total = 0
        for producto, cantidad in lineas:
            subtotal = producto.precio_venta * cantidad
            total += subtotal
            db.session.add(DetalleVenta(id_venta=venta.id_venta, id_producto=producto.id_producto,
                                        cantidad=cantidad, precio_unitario=producto.precio_venta,
                                        subtotal=subtotal))
            producto.stock -= cantidad  # descuenta del inventario

        venta.total_venta = total
        db.session.commit()
        flash(f"✅ Venta {numero} registrada | Total: Bs {total:.2f}", "success")
        return redirect(url_for("ventas.ventas"))

    return _pantalla(productos_json)


@bp.route("/comprobante_venta/<int:id_venta>")
@roles_permitidos(*ROLES)
def comprobante_venta(id_venta):
    venta = db.get_or_404(Venta, id_venta)
    detalles = (db.session.query(Producto.nombre_producto, DetalleVenta.cantidad,
                                 DetalleVenta.precio_unitario, DetalleVenta.subtotal)
                .join(Producto, DetalleVenta.id_producto == Producto.id_producto)
                .filter(DetalleVenta.id_venta == id_venta).all())
    subtotal = sum(d.subtotal for d in detalles) if detalles else 0
    return render_template("comprobante_venta.html", venta=venta, detalles=detalles,
                           subtotal=subtotal, iva=subtotal * 0.14, total_final=venta.total_venta)
