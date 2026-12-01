from datetime import datetime
from .extensiones import db

# ========== ROLES ==========
class Rol(db.Model):
    __tablename__ = 'rol'
    id_rol = db.Column(db.Integer, primary_key=True)
    nombre_rol = db.Column(db.String(50), unique=True, nullable=False)
    descripcion_rol = db.Column(db.String(200))
    
    def __repr__(self):
        return f'<Rol: {self.nombre_rol}>'


# ========== USUARIOS ==========
class Usuario(db.Model):
    __tablename__ = 'usuario'
    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(100), nullable=False)
    apellidos_usuario = db.Column(db.String(100), nullable=False)
    correo_usuario = db.Column(db.String(100), unique=True, nullable=False)
    contraseña_usuario = db.Column(db.String(255), nullable=False)
    id_rol = db.Column(db.Integer, db.ForeignKey('rol.id_rol'), nullable=False)
    activo = db.Column(db.Boolean, default=True)  # ✅ Campo nuevo agregado
    
    rol = db.relationship('Rol', backref='usuarios')
    
    def __repr__(self):
        return f'<Usuario: {self.nombre_usuario} {self.apellidos_usuario}>'



# ========== CATEGORÍAS ==========
class Categoria(db.Model):
    __tablename__ = 'categoria'
    id_categoria = db.Column(db.Integer, primary_key=True)
    nombre_categoria = db.Column(db.String(100), unique=True, nullable=False)
    
    def __repr__(self):
        return f'<Categoria: {self.nombre_categoria}>'

# ========== UNIDAD DE MEDIDA ==========
class UnidadMedida(db.Model):
    __tablename__ = 'unidad_medida'
    id_unidad_medida = db.Column(db.Integer, primary_key=True)
    nombre_unidad = db.Column(db.String(50), nullable=False)
    abreviatura = db.Column(db.String(10), nullable=False)
    
    def __repr__(self):
        return f'<UnidadMedida: {self.nombre_unidad}>'

# ========== PRODUCTOS ==========
class Producto(db.Model):
    __tablename__ = 'producto'
    id_producto = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nombre_producto = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text)
    marca = db.Column(db.String(100))
    precio_compra = db.Column(db.Float, nullable=False)
    precio_venta = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    stock_minimo = db.Column(db.Integer, nullable=False, default=5)
    id_categoria = db.Column(db.Integer, db.ForeignKey('categoria.id_categoria'), nullable=False)
    id_unidad_medida = db.Column(db.Integer, db.ForeignKey('unidad_medida.id_unidad_medida'), nullable=False)
    
    categoria = db.relationship('Categoria', backref='productos')
    unidad_medida = db.relationship('UnidadMedida', backref='productos')
    
    def __repr__(self):
        return f'<Producto: {self.nombre_producto}>'

# ========== PROVEEDORES ==========
class Proveedor(db.Model):
    __tablename__ = 'proveedor'
    id_proveedor = db.Column(db.Integer, primary_key=True)
    nit_proveedor = db.Column(db.String(20), unique=True, nullable=False)
    nombre_proveedor = db.Column(db.String(150), nullable=False)
    tipo_proveedor = db.Column(db.String(50), nullable=False)
    telefono_proveedor = db.Column(db.String(20))
    direccion_proveedor = db.Column(db.String(255))
    
    def __repr__(self):
        return f'<Proveedor: {self.nombre_proveedor}>'

# ========== CLIENTES ==========
class Cliente(db.Model):
    __tablename__ = 'cliente'
    id_cliente = db.Column(db.Integer, primary_key=True)
    ci_cliente = db.Column(db.String(20), unique=True, nullable=False)
    nombre_cliente = db.Column(db.String(150), nullable=False)
    
    def __repr__(self):
        return f'<Cliente: {self.nombre_cliente}>'

# ========== VENTAS ==========
class Venta(db.Model):
    __tablename__ = 'venta'
    id_venta = db.Column(db.Integer, primary_key=True)
    num_comprobante = db.Column(db.String(50), unique=True, nullable=False)
    id_cliente = db.Column(db.Integer, db.ForeignKey('cliente.id_cliente'), nullable=False)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuario.id_usuario'), nullable=False)
    fecha_venta = db.Column(db.DateTime, nullable=False, default=datetime.now)
    total_venta = db.Column(db.Float, nullable=False)
    
    cliente = db.relationship('Cliente', backref='ventas')
    usuario = db.relationship('Usuario', backref='ventas')
    
    def __repr__(self):
        return f'<Venta N°{self.num_comprobante} - Total: {self.total_venta}>'

# ========== DETALLE VENTA ==========
class DetalleVenta(db.Model):
    __tablename__ = 'detalle_venta'
    id_detalle = db.Column(db.Integer, primary_key=True)
    id_venta = db.Column(db.Integer, db.ForeignKey('venta.id_venta'), nullable=False)
    id_producto = db.Column(db.Integer, db.ForeignKey('producto.id_producto'), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Float, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
    
    venta = db.relationship('Venta', backref='detalles')
    producto = db.relationship('Producto', backref='detalles_venta')
    
    def __repr__(self):
        return f'<DetalleVenta: Prod {self.id_producto} x {self.cantidad} = {self.subtotal}>'

# ========== PEDIDOS / COMPRAS ==========
class Pedido(db.Model):
    __tablename__ = 'pedido'
    id_pedido = db.Column(db.Integer, primary_key=True)
    id_proveedor = db.Column(db.Integer, db.ForeignKey('proveedor.id_proveedor'), nullable=False)
    fecha_pedido = db.Column(db.DateTime, default=datetime.now)
    estado_pedido = db.Column(db.String(20), default='Pendiente')
    total_pedido = db.Column(db.Float, default=0.0)
    
    proveedor = db.relationship('Proveedor', backref='pedidos')
    detalles = db.relationship('DetallePedido', back_populates='pedido', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Pedido N°{self.id_pedido} - {self.estado_pedido}>'

class DetallePedido(db.Model):
    __tablename__ = 'detalle_pedido'
    id_detalle_pedido = db.Column(db.Integer, primary_key=True)
    id_pedido = db.Column(db.Integer, db.ForeignKey('pedido.id_pedido'), nullable=False)
    id_producto = db.Column(db.Integer, db.ForeignKey('producto.id_producto'), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio_compra = db.Column(db.Float, nullable=False)
    
    pedido = db.relationship('Pedido', back_populates='detalles')
    producto = db.relationship('Producto', backref='detalles_pedido')
    
    def __repr__(self):
        return f'<DetallePedido: Prod {self.id_producto} x {self.cantidad}>'



# ========== MODELO CONFIGURACIÓN ==========
class ConfiguracionSistema(db.Model):
    __tablename__ = 'configuracion_sistema'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre_empresa = db.Column(db.String(100), nullable=False, default='ConstruyeBien')
    direccion = db.Column(db.String(200), default='La Paz, Bolivia')
    telefono = db.Column(db.String(20), default='')
    correo = db.Column(db.String(100), default='')
    moneda = db.Column(db.String(10), default='Bs')
    bloqueo_sistema = db.Column(db.Boolean, default=False)
    mantenimiento_texto = db.Column(db.String(255), default='El sistema está en mantenimiento. Por favor intente más tarde.')
    actualizado_el = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    @staticmethod
    def obtener_config():
        """Obtiene la configuración única del sistema, la crea si no existe"""
        config = ConfiguracionSistema.query.first()
        if not config:
            config = ConfiguracionSistema()
            db.session.add(config)
            db.session.commit()
        return config
    
    def __repr__(self):
        return f'<Configuracion: {self.nombre_empresa}>'
