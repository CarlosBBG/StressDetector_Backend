# Punto de entrada de la API.
# Este módulo construye la aplicación Flask, conecta SQLAlchemy y registra
# los blueprints que exponen los endpoints REST.

from flask import Flask
from models import db
from config import Config


def create_app():
    # Crea y configura una instancia de la aplicación Flask.
    # Se usa el patrón de fábrica para que la app pueda importarse desde
    # pruebas, servidores WSGI o scripts sin ejecutarse automáticamente.
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    # Las rutas se importan aquí para evitar dependencias circulares durante
    # la carga inicial de la aplicación.
    from routes.auth import auth_bp
    from routes.measurements import meas_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(meas_bp)

    # Crea las tablas declaradas por los modelos cuando todavía no existen.
    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=False, host='0.0.0.0', port=5000)
