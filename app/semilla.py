"""Datos iniciales. Solo se insertan cuando faltan (no pisa lo existente)."""
from werkzeug.security import generate_password_hash

from .extensiones import db
from .modelos import (Categoria, ConfiguracionSistema, Rol, UnidadMedida,
                      Usuario)

ROLES = [
    ("Administrador", "Acceso completo al sistema"),
    ("Cajero", "Solo ventas y facturación"),
    ("Almacenador", "Inventario y compras"),
    ("Supervisor", "Supervisión y reportes del sistema"),
]
UNIDADES = [("Unidad", "u"), ("Caja", "cja"), ("Paquete", "paq"),
            ("Kilogramo", "kg"), ("Metro", "m"), ("Litros", "L")]
CATEGORIAS = ["Materiales de Construcción", "Herramientas", "Accesorios"]


def cargar_datos_iniciales(app):
    if Rol.query.count() == 0:
        db.session.add_all([Rol(nombre_rol=n, descripcion_rol=d) for n, d in ROLES])
        db.session.commit()

    for nombre, abr in UNIDADES:
        if not UnidadMedida.query.filter_by(nombre_unidad=nombre).first():
            db.session.add(UnidadMedida(nombre_unidad=nombre, abreviatura=abr))
    db.session.commit()

    if Categoria.query.count() == 0:
        db.session.add_all([Categoria(nombre_categoria=n) for n in CATEGORIAS])
        db.session.commit()

    if Usuario.query.count() == 0:
        rol_admin = Rol.query.filter_by(nombre_rol="Administrador").first()
        db.session.add(Usuario(
            nombre_usuario=app.config["ADMIN_NOMBRE"],
            apellidos_usuario=app.config["ADMIN_APELLIDOS"],
            correo_usuario=app.config["ADMIN_CORREO"],
            contraseña_usuario=generate_password_hash(app.config["ADMIN_PASSWORD"]),
            id_rol=rol_admin.id_rol,
        ))
        db.session.commit()

    ConfiguracionSistema.obtener_config()  # crea la fila única si no existe
