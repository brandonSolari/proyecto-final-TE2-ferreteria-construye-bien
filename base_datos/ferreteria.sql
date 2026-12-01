BEGIN TRANSACTION;
CREATE TABLE categoria (
	id_categoria INTEGER NOT NULL, 
	nombre_categoria VARCHAR(100) NOT NULL, 
	PRIMARY KEY (id_categoria), 
	UNIQUE (nombre_categoria)
);
INSERT INTO "categoria" VALUES(1,'Materiales de Construcción');
INSERT INTO "categoria" VALUES(2,'Herramientas');
INSERT INTO "categoria" VALUES(3,'Accesorios');
CREATE TABLE cliente (
	id_cliente INTEGER NOT NULL, 
	ci_cliente VARCHAR(20) NOT NULL, 
	nombre_cliente VARCHAR(150) NOT NULL, 
	PRIMARY KEY (id_cliente), 
	UNIQUE (ci_cliente)
);
INSERT INTO "cliente" VALUES(1,'24234355','roberto');
INSERT INTO "cliente" VALUES(2,'564567','valentina');
INSERT INTO "cliente" VALUES(3,'546546','miguel');
INSERT INTO "cliente" VALUES(4,'96563535','valerio');
INSERT INTO "cliente" VALUES(5,'3452556','agustin');
INSERT INTO "cliente" VALUES(6,'23424324','santos');
INSERT INTO "cliente" VALUES(7,'4535','limbert');
INSERT INTO "cliente" VALUES(8,'5654646','maria');
INSERT INTO "cliente" VALUES(9,'45456','ramiro');
INSERT INTO "cliente" VALUES(10,'3242455','roger');
CREATE TABLE configuracion_sistema (
	id INTEGER NOT NULL, 
	nombre_empresa VARCHAR(100) NOT NULL, 
	direccion VARCHAR(200), 
	telefono VARCHAR(20), 
	correo VARCHAR(100), 
	moneda VARCHAR(10), 
	bloqueo_sistema BOOLEAN, 
	mantenimiento_texto VARCHAR(255), 
	actualizado_el DATETIME, 
	PRIMARY KEY (id)
);
INSERT INTO "configuracion_sistema" VALUES(1,'ConstruyeBien','La Paz, Bolivia','','','Bs',0,'El sistema está en mantenimiento. Por favor intente más tarde.','2026-11-24 19:04:48.608969');
CREATE TABLE detalle_pedido (
	id_detalle_pedido INTEGER NOT NULL, 
	id_pedido INTEGER NOT NULL, 
	id_producto INTEGER NOT NULL, 
	cantidad INTEGER NOT NULL, 
	precio_compra FLOAT NOT NULL, 
	PRIMARY KEY (id_detalle_pedido), 
	FOREIGN KEY(id_pedido) REFERENCES pedido (id_pedido), 
	FOREIGN KEY(id_producto) REFERENCES producto (id_producto)
);
INSERT INTO "detalle_pedido" VALUES(1,1,1,350,68.0);
INSERT INTO "detalle_pedido" VALUES(2,2,6,5000,1.2);
INSERT INTO "detalle_pedido" VALUES(3,3,1,100,62.0);
INSERT INTO "detalle_pedido" VALUES(4,4,1,50,62.0);
CREATE TABLE detalle_venta (
	id_detalle INTEGER NOT NULL, 
	id_venta INTEGER NOT NULL, 
	id_producto INTEGER NOT NULL, 
	cantidad INTEGER NOT NULL, 
	precio_unitario FLOAT NOT NULL, 
	subtotal FLOAT NOT NULL, 
	PRIMARY KEY (id_detalle), 
	FOREIGN KEY(id_venta) REFERENCES venta (id_venta), 
	FOREIGN KEY(id_producto) REFERENCES producto (id_producto)
);
INSERT INTO "detalle_venta" VALUES(1,1,5,2,420.0,840.0);
INSERT INTO "detalle_venta" VALUES(2,2,6,500,1.5,750.0);
INSERT INTO "detalle_venta" VALUES(3,3,9,6,55.0,330.0);
INSERT INTO "detalle_venta" VALUES(4,4,6,650,1.5,975.0);
INSERT INTO "detalle_venta" VALUES(5,5,10,10,40.0,400.0);
INSERT INTO "detalle_venta" VALUES(6,6,5,4,420.0,1680.0);
INSERT INTO "detalle_venta" VALUES(7,7,6,200,1.5,300.0);
INSERT INTO "detalle_venta" VALUES(8,8,6,2000,1.5,3000.0);
INSERT INTO "detalle_venta" VALUES(9,9,3,55,35.0,1925.0);
INSERT INTO "detalle_venta" VALUES(10,10,1,650,68.0,44200.0);
CREATE TABLE pedido (
	id_pedido INTEGER NOT NULL, 
	id_proveedor INTEGER NOT NULL, 
	fecha_pedido DATETIME, 
	estado_pedido VARCHAR(20), 
	total_pedido FLOAT, 
	PRIMARY KEY (id_pedido), 
	FOREIGN KEY(id_proveedor) REFERENCES proveedor (id_proveedor)
);
INSERT INTO "pedido" VALUES(1,7,'2026-11-20 00:00:00.000000','Recibido',23800.0);
INSERT INTO "pedido" VALUES(2,6,'2026-11-20 00:00:00.000000','Recibido',6000.0);
INSERT INTO "pedido" VALUES(3,7,'2026-11-21 00:00:00.000000','Recibido',6200.0);
INSERT INTO "pedido" VALUES(4,7,'2026-11-21 00:00:00.000000','Recibido',3100.0);
CREATE TABLE producto (
	id_producto INTEGER NOT NULL, 
	codigo VARCHAR(20) NOT NULL, 
	nombre_producto VARCHAR(150) NOT NULL, 
	descripcion TEXT, 
	marca VARCHAR(100), 
	precio_compra FLOAT NOT NULL, 
	precio_venta FLOAT NOT NULL, 
	stock INTEGER NOT NULL, 
	stock_minimo INTEGER NOT NULL, 
	id_categoria INTEGER NOT NULL, 
	id_unidad_medida INTEGER NOT NULL, 
	PRIMARY KEY (id_producto), 
	UNIQUE (codigo), 
	FOREIGN KEY(id_categoria) REFERENCES categoria (id_categoria), 
	FOREIGN KEY(id_unidad_medida) REFERENCES unidad_medida (id_unidad_medida)
);
INSERT INTO "producto" VALUES(1,'MAT-001','Cemento Portland 42.5 (bolsa 50kg)','cemento viacha bolsa','Viacha',62.0,68.0,50,50,1,1);
INSERT INTO "producto" VALUES(2,'MAT-002','Cemento Portland 32.5 (bolsa 50kg)','','Camba',58.0,64.0,150,50,1,1);
INSERT INTO "producto" VALUES(3,'MAT-003','Cal Hidratada (bolsa 20kg)','','Inser Paz',30.0,35.0,25,30,1,1);
INSERT INTO "producto" VALUES(4,'MAT-004','Arena Fina ','se vende por cubos 1 unidad de cubo 380 bs','Materiales San Francisco',350.0,380.0,15,3,1,1);
INSERT INTO "producto" VALUES(5,'MAT-005','Grava 3/4"','unidad es igual a 1 cubo','Materiales San Francisco',390.0,420.0,2,2,1,1);
INSERT INTO "producto" VALUES(6,'MAT-007','Ladrillo Hueco 12x25x25cm','','Inser Paz',1.2,1.5,3150,300,1,1);
INSERT INTO "producto" VALUES(7,'FIE-008','Varilla Corrugada Ø 8mm (6m)','','Fierros y Aceros del Sur',100.0,115.0,50,15,1,1);
INSERT INTO "producto" VALUES(8,'FIE-010','Varilla Corrugada Ø 12mm (6m)','','Fierros y Aceros del Sur',150.0,180.0,50,15,1,1);
INSERT INTO "producto" VALUES(9,'FIE-011','Alambre Recocido N°16 (kg)','unidad = kilo','Hierros y Materiales Andinos',50.0,55.0,74,20,1,4);
INSERT INTO "producto" VALUES(10,'FIE-012','Clavos con cabeza 3" (caja 1kg)','','Hierros y Materiales Andinos',35.0,40.0,50,20,1,4);
INSERT INTO "producto" VALUES(11,'PVC-015','Tubo PVC Desagüe 4" (3m)','','Construcciones y Servicios del Sur',145.0,152.0,40,10,1,1);
INSERT INTO "producto" VALUES(12,'PVC-016','Codo PVC 90° ½"','','Construcciones y Servicios del Sur',45.0,50.0,50,20,1,1);
CREATE TABLE proveedor (
	id_proveedor INTEGER NOT NULL, 
	nit_proveedor VARCHAR(20) NOT NULL, 
	nombre_proveedor VARCHAR(150) NOT NULL, 
	tipo_proveedor VARCHAR(50) NOT NULL, 
	telefono_proveedor VARCHAR(20), 
	direccion_proveedor VARCHAR(255), 
	PRIMARY KEY (id_proveedor), 
	UNIQUE (nit_proveedor)
);
INSERT INTO "proveedor" VALUES(1,'12345678','Ferretería El Constructor','Ferretería','2244556','La Paz, Av. Montes 678, Zona Central');
INSERT INTO "proveedor" VALUES(2,'23456789','Materiales y Construcción SRL','Construcción','2288990','La Paz, Calle México 345, Zona San Jorge');
INSERT INTO "proveedor" VALUES(3,'34567890','Ferretería La Boliviana','Ferretería','2823344','El Alto, Av. 6 de Marzo, Edificio B, Zona 12');
INSERT INTO "proveedor" VALUES(4,'45678901','Construcciones y Servicios del Sur','Materiales de Construcción','5256789','Oruro, Av. Cívica 567, Barrio Ferroviario');
INSERT INTO "proveedor" VALUES(5,'56789012','Ferretería San Martín','Ferretería','4258899','Cochabamba, Av. Blanco Galindo Km 4');
INSERT INTO "proveedor" VALUES(6,'102030401','Ladrillos Inser Paz','Ladrillos y Bloques','2211221','La Paz, Zona Villa Fátima, Av. Panamericana s/n');
INSERT INTO "proveedor" VALUES(7,'203040502','Cemento Viacha S.A.','Cemento y Cal','2233445','Viacha, Carretera a Oruro Km 18');
INSERT INTO "proveedor" VALUES(8,'304050603','Cemento Camba S.R.L.','cemento','2255667','La Paz, Zona Industrial de Senkata');
INSERT INTO "proveedor" VALUES(9,'405060704','Fierros y Aceros del Sur','Acero y Fierro','2277889','El Alto, Av. Juan Pablo II, Zona 5');
INSERT INTO "proveedor" VALUES(10,'506070805','Cemento Cola Bolivia','Pegamentos y Adhesivos','2299001','La Paz, Calle México 456, Zona Central');
INSERT INTO "proveedor" VALUES(11,'607080906','Viguetas y Prefabricados','Elementos Estructurales','2411223','El Alto, Zona Villa Dolores, Av. 6 de Marzo');
INSERT INTO "proveedor" VALUES(12,'708090007','Hierros y Materiales Andinos','Fierro y Materiales','2433445','La Paz, Av. Perú 789, Zona Miraflores');
CREATE TABLE rol (
	id_rol INTEGER NOT NULL, 
	nombre_rol VARCHAR(50) NOT NULL, 
	descripcion_rol VARCHAR(200), 
	PRIMARY KEY (id_rol), 
	UNIQUE (nombre_rol)
);
INSERT INTO "rol" VALUES(1,'Administrador','Acceso completo al sistema');
INSERT INTO "rol" VALUES(2,'Cajero','Solo ventas y facturación');
INSERT INTO "rol" VALUES(3,'Almacenador','Inventario y compras');
INSERT INTO "rol" VALUES(4,'Supervisor','Supervisión y reportes del sistema');
CREATE TABLE unidad_medida (
	id_unidad_medida INTEGER NOT NULL, 
	nombre_unidad VARCHAR(50) NOT NULL, 
	abreviatura VARCHAR(10) NOT NULL, 
	PRIMARY KEY (id_unidad_medida)
);
INSERT INTO "unidad_medida" VALUES(1,'Unidad','u');
INSERT INTO "unidad_medida" VALUES(2,'Caja','cja');
INSERT INTO "unidad_medida" VALUES(3,'Paquete','paq');
INSERT INTO "unidad_medida" VALUES(4,'Kilogramo','kg');
INSERT INTO "unidad_medida" VALUES(5,'Metro','m');
INSERT INTO "unidad_medida" VALUES(6,'Litros','L');
CREATE TABLE usuario (
	id_usuario INTEGER NOT NULL, 
	nombre_usuario VARCHAR(100) NOT NULL, 
	apellidos_usuario VARCHAR(100) NOT NULL, 
	correo_usuario VARCHAR(100) NOT NULL, 
	"contraseña_usuario" VARCHAR(255) NOT NULL, 
	id_rol INTEGER NOT NULL, 
	activo BOOLEAN, 
	PRIMARY KEY (id_usuario), 
	UNIQUE (correo_usuario), 
	FOREIGN KEY(id_rol) REFERENCES rol (id_rol)
);
INSERT INTO "usuario" VALUES(1,'ZIBEON','MAMANI GUTIERREZ','ziber@admin.com','scrypt:32768:8:1$BZJxmuumF4phZv8z$a637f000ab44517846d92c3f862c59ce00677b8ff599e2e94f28728a44a76e2ff038d5f5cd983fa4ec8a1fa4830f26b9672a6ce651cd0e9335018ee228a485e7',1,1);
INSERT INTO "usuario" VALUES(2,'BRANDON','SOLARI CONDORI','brandon@supervisor.com','scrypt:32768:8:1$4SW1Cbz5m8IDkU8c$b8a5306e94e219d09e36ec6bdbe696e87de53442d68e0860bfac8ac010ba7793172241a396f1d654be1d59748dc511a9d93953f60c3c50c3c9be8011211bfa3d',4,1);
INSERT INTO "usuario" VALUES(3,'JOSE','AJATA MAMANI','jose@cajero.com','scrypt:32768:8:1$RoIl09KIRJVYNtDk$3559d975ca3895976913f5f7534363ddfc198427c23b5de1aa3d7cc7dfd6d879d1b937f19bac54ea06e544a5586d168d73c2186dd6346acdb2972f2266758bb9',2,1);
INSERT INTO "usuario" VALUES(4,'EZEQUIEL','BERNABE SURCO','ezequiel@almacenador.com','scrypt:32768:8:1$Tl0pVAzL4W0zhdyY$5ba7266a89f285e1299a6d5a0bd3755cc27052e58fa93d4b1c77835316e94c5d1e624bc135aa68304699b22b7ba2bd2ecec5e1980db0bd3365948bacea446c35',3,1);
CREATE TABLE venta (
	id_venta INTEGER NOT NULL, 
	num_comprobante VARCHAR(50) NOT NULL, 
	id_cliente INTEGER NOT NULL, 
	id_usuario INTEGER NOT NULL, 
	fecha_venta DATETIME NOT NULL, 
	total_venta FLOAT NOT NULL, 
	PRIMARY KEY (id_venta), 
	UNIQUE (num_comprobante), 
	FOREIGN KEY(id_cliente) REFERENCES cliente (id_cliente), 
	FOREIGN KEY(id_usuario) REFERENCES usuario (id_usuario)
);
INSERT INTO "venta" VALUES(1,'COMP-000001',1,1,'2026-11-20 15:21:52.654488',840.0);
INSERT INTO "venta" VALUES(2,'COMP-000002',2,1,'2026-11-20 15:22:32.151794',750.0);
INSERT INTO "venta" VALUES(3,'COMP-000003',3,1,'2026-11-20 15:23:11.802075',330.0);
INSERT INTO "venta" VALUES(4,'COMP-000004',4,1,'2026-11-20 15:23:56.620183',975.0);
INSERT INTO "venta" VALUES(5,'COMP-000005',5,1,'2026-11-20 15:24:19.685507',400.0);
INSERT INTO "venta" VALUES(6,'COMP-000006',6,1,'2026-11-20 15:25:03.839694',1680.0);
INSERT INTO "venta" VALUES(7,'COMP-000007',7,1,'2026-11-20 15:25:48.941846',300.0);
INSERT INTO "venta" VALUES(8,'COMP-000008',8,1,'2026-11-20 15:28:18.559877',3000.0);
INSERT INTO "venta" VALUES(9,'COMP-000009',9,1,'2026-11-20 15:29:37.505565',1925.0);
INSERT INTO "venta" VALUES(10,'COMP-000010',10,1,'2026-11-21 16:04:47.851896',44200.0);
COMMIT;
