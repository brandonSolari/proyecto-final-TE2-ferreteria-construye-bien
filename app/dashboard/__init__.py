"""Panel principal con métricas del negocio."""
from datetime import date, datetime, time, timedelta

from flask import Blueprint, render_template, session

from ..extensiones import db
from ..modelos import DetalleVenta, Pedido, Producto, Venta
from ..utils import login_requerido

bp = Blueprint("dashboard", __name__)

DIAS_ES = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


def _ventas_del_dia(dia):
    """Suma de ventas de un día (consulta por rango: portable SQLite/PostgreSQL)."""
    inicio = datetime.combine(dia, time.min)
    fin = inicio + timedelta(days=1)
    return (db.session.query(db.func.sum(Venta.total_venta))
            .filter(Venta.fecha_venta >= inicio, Venta.fecha_venta < fin)
            .scalar() or 0)


@bp.route("/menu")
@login_requerido
def menu():
    hoy = date.today()
    bajo_minimo = Producto.stock <= Producto.stock_minimo

    total_compras = (db.session.query(db.func.sum(Pedido.total_pedido))
                     .filter(Pedido.estado_pedido == "Recibido").scalar() or 0)

    productos_mas_vendidos = (
        db.session.query(Producto.nombre_producto,
                         db.func.sum(DetalleVenta.cantidad).label("total_vendido"))
        .join(DetalleVenta, Producto.id_producto == DetalleVenta.id_producto)
        .group_by(Producto.id_producto, Producto.nombre_producto)
        .order_by(db.desc("total_vendido")).limit(3).all())

    dias_nombres, ventas_valores = [], []
    for i in range(6, -1, -1):
        dia = hoy - timedelta(days=i)
        dias_nombres.append(DIAS_ES[dia.weekday()])
        ventas_valores.append(_ventas_del_dia(dia))
    max_valor = max(ventas_valores) if ventas_valores else 0

    return render_template(
        "menu.html",
        usuario=session.get("usuario_nombre", "Usuario"),
        rol_id=session.get("rol_id"),
        productos_bajos=Producto.query.filter(bajo_minimo).count(),
        total_productos=Producto.query.count(),
        ventas_hoy=_ventas_del_dia(hoy),
        total_compras=total_compras,
        productos_reponer=Producto.query.filter(bajo_minimo).order_by(Producto.stock.asc()).limit(4).all(),
        productos_bajos_lista=Producto.query.filter(bajo_minimo).order_by(Producto.stock.asc()).limit(3).all(),
        productos_mas_vendidos=productos_mas_vendidos,
        dias_nombres=dias_nombres,
        ventas_valores=ventas_valores,
        max_valor=max_valor if max_valor > 0 else 1,
    )
