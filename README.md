# Sistema web de compra y venta — Ferretería Construye Bien

Aplicación Flask con el patrón **Application Factory** (`create_app()`), blueprints por módulo,
autenticación con roles, panel con métricas, CRUD, Bootstrap 5 y SQLAlchemy.

## Estructura

```
run.py                  punto de entrada  (app = create_app())
config.py               configuración (variables de entorno)
app/
  __init__.py           create_app(): extensiones -> blueprints -> tablas/datos iniciales
  extensiones.py        db = SQLAlchemy()  (sin app; se conecta con init_app)
  modelos.py            12 tablas
  utils.py              @login_requerido, @roles_permitidos(...)
  semilla.py            roles, unidades, categorías y admin inicial
  auth/ dashboard/ productos/ proveedores/ compras/ ventas/ reportes/ usuarios/ configuracion/
  templates/  static/
tests/test_app.py       19 pruebas automáticas
base_datos/             ferreteria.db (SQLite local) y ferreteria.sql (volcado)
```

## Roles

| Rol | Acceso |
|---|---|
| Administrador | todo |
| Supervisor | inicio, ventas, productos, compras, proveedores, reportes |
| Almacenador | inicio, productos, compras, proveedores |
| Cajero | inicio, ventas |

Los permisos se validan en el servidor (no solo se oculta el menú).

## Ejecutar en local

```bash
python -m venv venv
venv\Scripts\activate            # Windows   (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python run.py                    # http://127.0.0.1:5000
python -m unittest -v            # pruebas
```

## Desplegar en Render (con PostgreSQL)

1. Sube el proyecto a un repositorio **público** de GitHub (el `.gitignore` ya excluye `venv/`).
2. En Render: **New > PostgreSQL** (plan gratuito). Copia la *Internal Database URL*.
3. **New > Web Service** conectado al repositorio:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn run:app`
4. En *Environment* agrega:
   - `DATABASE_URL` = la URL de PostgreSQL del paso 2
   - `SECRET_KEY` = un texto largo y aleatorio
   - `PYTHON_VERSION` = `3.12.3`
   - (opcional) `ADMIN_CORREO`, `ADMIN_PASSWORD` para el administrador inicial
5. Al primer arranque se crean las tablas y los datos iniciales. La base de PostgreSQL empieza
   vacía: registra algunos productos y proveedores antes de la demostración.

> SQLite en Render se borra en cada despliegue (disco temporal). Por eso se usa PostgreSQL.
