"""Extensiones de Flask creadas SIN aplicación.

Se conectan a la app dentro de create_app() con init_app().
Así otros módulos pueden importar `db` sin importar la app (evita
importaciones circulares y permite crear varias instancias de la app).
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
