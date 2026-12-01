"""Reportes imprimibles: ventas por fechas, stock bajo y compras por mes."""
from datetime import datetime, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..modelos import Pedido, Producto, Venta
from ..utils import SUPERVISOR, roles_permitidos

bp = Blueprint("reportes", __name__)
ROLES = (SUPERVISOR,)


@bp.route("/reportes")
@roles_permitidos(*ROLES)
def reportes():
    productos_bajos = Producto.query.filter(Producto.stock <= Producto.stock_minimo).all()
    return render_template("reportes.html", productos_bajos=productos_bajos)


@bp.route("/reportes/ventas")
@roles_permitidos(*ROLES)
def reporte_ventas():
    fecha_inicio = request.args.get("fecha_inicio")
    fecha_fin = request.args.get("fecha_fin")
    if not fecha_inicio or not fecha_fin:
        flash("⚠️ Selecciona ambas fechas", "error")
        return redirect(url_for("reportes.reportes"))
    try:
        inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d")
        fin = datetime.strptime(fecha_fin, "%Y-%m-%d") + timedelta(days=1)  # incluye el día final
    except ValueError:
        flash("⚠️ Formato de fecha inválido", "error")
        return redirect(url_for("reportes.reportes"))

    ventas = (Venta.query.filter(Venta.fecha_venta >= inicio, Venta.fecha_venta < fin)
              .order_by(Venta.fecha_venta).all())
    return render_template("reporte_ventas.html", ventas=ventas,
                           fecha_inicio=fecha_inicio, fecha_fin=fecha_fin,
                           total_general=sum(v.total_venta for v in ventas))


@bp.route("/reportes/stock-bajo")
@roles_permitidos(*ROLES)
def reporte_stock_bajo():
    productos_bajos = Producto.query.filter(Producto.stock <= Producto.stock_minimo).all()
    return render_template("reporte_stock.html", productos_bajos=productos_bajos, now=datetime.now)


@bp.route("/reportes/compras")
@roles_permitidos(*ROLES)
def reporte_compras():
    mes = request.args.get("mes")
    try:
        anio, numero_mes = (int(x) for x in mes.split("-"))
        inicio = datetime(anio, numero_mes, 1)
    except (AttributeError, ValueError):
        flash("⚠️ Selecciona mes y año", "error")
        return redirect(url_for("reportes.reportes"))
    fin = datetime(anio + (numero_mes == 12), numero_mes % 12 + 1, 1)

    pedidos = (Pedido.query.filter(Pedido.fecha_pedido >= inicio, Pedido.fecha_pedido < fin)
               .order_by(Pedido.fecha_pedido.desc()).all())
    return render_template("reporte_compras.html", pedidos=pedidos, mes=mes)
