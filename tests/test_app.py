"""Pruebas automáticas.  Ejecutar:  python -m unittest -v"""
import unittest
from datetime import date

from app import create_app
from app.extensiones import db
from app.modelos import Cliente, Pedido, Producto, Proveedor, Rol, Usuario, Venta
from config import TestConfig

ADMIN = ("ziber@admin.com", "ziber123")


class Base(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        self.c = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def login(self, correo=ADMIN[0], clave=ADMIN[1], client=None):
        return (client or self.c).post("/login", data={"correo": correo, "contraseña": clave},
                                       follow_redirects=True)

    def crear_usuario(self, rol, correo):
        from werkzeug.security import generate_password_hash
        r = Rol.query.filter_by(nombre_rol=rol).first()
        db.session.add(Usuario(nombre_usuario=rol, apellidos_usuario="Prueba", correo_usuario=correo,
                               contraseña_usuario=generate_password_hash("clave123"), id_rol=r.id_rol))
        db.session.commit()

    def producto(self, stock=10, codigo="P1"):
        p = Producto(codigo=codigo, nombre_producto="Cemento", precio_compra=50, precio_venta=70,
                     stock=stock, stock_minimo=5, id_categoria=1, id_unidad_medida=1)
        db.session.add(p)
        db.session.commit()
        return p


class TestFactory(Base):
    def test_cada_llamada_crea_una_app_independiente(self):
        otra = create_app(TestConfig)
        self.assertIsNot(self.app, otra)

    def test_blueprints_registrados(self):
        esperados = {"auth", "dashboard", "productos", "proveedores", "compras",
                     "ventas", "reportes", "usuarios", "configuracion"}
        self.assertEqual(esperados, set(self.app.blueprints))

    def test_semilla(self):
        self.assertEqual(4, Rol.query.count())
        self.assertEqual(1, Usuario.query.count())

    def test_no_existe_ruta_reset_admin(self):
        self.assertEqual(404, self.c.get("/reset_admin").status_code)


class TestAuth(Base):
    def test_sin_sesion_redirige_a_login(self):
        r = self.c.get("/productos")
        self.assertEqual(302, r.status_code)
        self.assertIn("/login", r.headers["Location"])

    def test_login_correcto_e_incorrecto(self):
        self.assertIn(b"Bienvenido", self.login().data)
        self.c.get("/logout")
        self.assertIn("incorrectos".encode(), self.login(clave="mala").data)

    def test_usuario_desactivado_no_entra(self):
        self.crear_usuario("Cajero", "caja@x.com")
        u = Usuario.query.filter_by(correo_usuario="caja@x.com").first()
        u.activo = False
        db.session.commit()
        self.assertIn("desactivado".encode(), self.login("caja@x.com", "clave123").data)


class TestRoles(Base):
    def acceso(self, rol, ruta):
        if not Usuario.query.filter_by(correo_usuario=f"{rol}@x.com").first():
            self.crear_usuario(rol, f"{rol}@x.com")
        c = self.app.test_client()
        self.login(f"{rol}@x.com", "clave123", client=c)
        return c.get(ruta).status_code

    def test_matriz_de_permisos(self):
        # (rol, ruta, ¿permitido?)
        casos = [
            ("Cajero", "/ventas", True), ("Cajero", "/productos", False),
            ("Cajero", "/reportes", False), ("Cajero", "/usuarios", False),
            ("Almacenador", "/productos", True), ("Almacenador", "/compras", True),
            ("Almacenador", "/ventas", False), ("Almacenador", "/reportes", False),
            ("Supervisor", "/reportes", True), ("Supervisor", "/ventas", True),
            ("Supervisor", "/usuarios", False), ("Supervisor", "/configuracion", False),
        ]
        for rol, ruta, ok in casos:
            with self.subTest(rol=rol, ruta=ruta):
                self.assertEqual(200 if ok else 302, self.acceso(rol, ruta))

    def test_admin_accede_a_todo(self):
        self.login()
        for ruta in ["/menu", "/productos", "/proveedores", "/compras", "/ventas",
                     "/reportes", "/usuarios", "/configuracion", "/reportes/stock-bajo"]:
            with self.subTest(ruta=ruta):
                self.assertEqual(200, self.c.get(ruta).status_code)


class TestProductos(Base):
    def test_crud_completo(self):
        self.login()
        datos = dict(codigo="C1", nombre_producto="Clavos", marca="X", id_categoria=1,
                     id_unidad_medida=1, precio_compra="1.5", precio_venta="2.5",
                     stock="100", stock_minimo="10", descripcion="")
        self.c.post("/productos", data=datos)
        p = Producto.query.filter_by(codigo="C1").first()
        self.assertIsNotNone(p)
        # duplicado
        self.c.post("/productos", data=datos)
        self.assertEqual(1, Producto.query.filter_by(codigo="C1").count())
        # editar (ruta nueva)
        self.assertEqual(200, self.c.get(f"/productos/editar/{p.id_producto}").status_code)
        datos["nombre_producto"] = "Clavos 2 pulgadas"
        self.c.post(f"/productos/editar/{p.id_producto}", data=datos)
        self.assertEqual("Clavos 2 pulgadas", db.session.get(Producto, p.id_producto).nombre_producto)
        # eliminar
        self.c.post(f"/productos/eliminar/{p.id_producto}")
        self.assertIsNone(db.session.get(Producto, p.id_producto))

    def test_numero_invalido_no_rompe(self):
        self.login()
        r = self.c.post("/productos", data=dict(codigo="Z", nombre_producto="Z", id_categoria=1,
                        id_unidad_medida=1, precio_compra="abc", precio_venta="1", stock="1"))
        self.assertEqual(302, r.status_code)
        self.assertEqual(0, Producto.query.count())


class TestCompras(Base):
    def nuevo_pedido(self, p, estado):
        db.session.add(Proveedor(nit_proveedor="1", nombre_proveedor="Prov", tipo_proveedor="Local"))
        db.session.commit()
        return self.c.post("/compras", data={
            "id_proveedor": 1, "fecha_pedido": date.today().isoformat(), "estado_pedido": estado,
            "id_producto[]": [p.id_producto], "cantidad[]": ["20"], "precio_compra[]": ["55"]})

    def test_pedido_pendiente_no_toca_stock_y_recibir_si(self):
        self.login()
        p = self.producto(stock=10)
        self.nuevo_pedido(p, "Pendiente")
        self.assertEqual(10, db.session.get(Producto, p.id_producto).stock)
        ped = Pedido.query.first()
        self.assertEqual(1100, ped.total_pedido)
        self.c.post(f"/compras/recibir/{ped.id_pedido}")      # antes daba 405
        db.session.expire_all()
        self.assertEqual(30, db.session.get(Producto, p.id_producto).stock)
        self.assertEqual("Recibido", Pedido.query.first().estado_pedido)
        # recibir dos veces no duplica
        self.c.post(f"/compras/recibir/{ped.id_pedido}")
        db.session.expire_all()
        self.assertEqual(30, db.session.get(Producto, p.id_producto).stock)

    def test_pedido_recibido_suma_stock_y_eliminar_lo_revierte(self):
        self.login()
        p = self.producto(stock=10)
        self.nuevo_pedido(p, "Recibido")
        db.session.expire_all()
        self.assertEqual(30, db.session.get(Producto, p.id_producto).stock)
        self.c.post(f"/compras/eliminar/{Pedido.query.first().id_pedido}")
        db.session.expire_all()
        self.assertEqual(10, db.session.get(Producto, p.id_producto).stock)
        self.assertEqual(0, Pedido.query.count())


class TestVentas(Base):
    def vender(self, p, cant):
        return self.c.post("/ventas", data={"ci_cliente": "123", "nombre_cliente": "Juan",
                           "id_producto[]": [p.id_producto], "cantidad[]": [str(cant)]})

    def test_venta_descuenta_stock_y_genera_comprobante(self):
        self.login()
        p = self.producto(stock=10)
        self.vender(p, 3)
        db.session.expire_all()
        self.assertEqual(7, db.session.get(Producto, p.id_producto).stock)
        v = Venta.query.first()
        self.assertEqual("COMP-000001", v.num_comprobante)
        self.assertEqual(210, v.total_venta)
        self.assertEqual(200, self.c.get(f"/comprobante_venta/{v.id_venta}").status_code)
        self.vender(p, 1)
        self.assertEqual("COMP-000002", Venta.query.order_by(Venta.id_venta.desc()).first().num_comprobante)

    def test_stock_insuficiente_no_registra_nada(self):
        self.login()
        p = self.producto(stock=2)
        self.vender(p, 5)
        db.session.expire_all()
        self.assertEqual(0, Venta.query.count())
        self.assertEqual(0, Cliente.query.count())
        self.assertEqual(2, db.session.get(Producto, p.id_producto).stock)


class TestReportes(Base):
    def test_reporte_ventas_incluye_el_dia_final(self):
        self.login()
        p = self.producto()
        TestVentas.vender(self, p, 1)
        hoy = date.today().isoformat()
        r = self.c.get(f"/reportes/ventas?fecha_inicio={hoy}&fecha_fin={hoy}")
        self.assertIn(b"COMP-000001", r.data)

    def test_reporte_compras_por_mes(self):
        self.login()
        r = self.c.get(f"/reportes/compras?mes={date.today():%Y-%m}")
        self.assertEqual(200, r.status_code)


class TestUsuariosYConfig(Base):
    def test_admin_crea_usuario_y_no_puede_borrarse_a_si_mismo(self):
        self.login()
        self.c.post("/usuarios/guardar", data=dict(nombre_usuario="Ana", apellidos_usuario="Paz",
                    correo_usuario="ana@x.com", contraseña="secreta1", id_rol=2))
        self.assertIsNotNone(Usuario.query.filter_by(correo_usuario="ana@x.com").first())
        self.c.post("/usuarios/eliminar/1")
        self.assertIsNotNone(db.session.get(Usuario, 1))
        self.c.post("/usuarios/desactivar/1")
        self.assertTrue(db.session.get(Usuario, 1).activo)

    def test_bloqueo_del_sistema(self):
        self.login()
        self.c.post("/configuracion/bloquear_sistema", data={"mensaje_mantenimiento": "Volvemos pronto"})
        r = self.app.test_client().get("/menu")   # cualquier otro usuario / visitante
        self.assertIn(b"Volvemos pronto", r.data)
        self.assertEqual(200, self.c.get("/menu").status_code)   # admin 1 sigue entrando


if __name__ == "__main__":
    unittest.main()
