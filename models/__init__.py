# Inicialización compartida de los modelos.
# Este archivo tiene una responsabilidad concreta: expone db, la instancia
# de SQLAlchemy que importan los modelos y la fábrica de la aplicación.

from flask_sqlalchemy import SQLAlchemy

# La conexión real se configura después en `create_app`.
db = SQLAlchemy()
