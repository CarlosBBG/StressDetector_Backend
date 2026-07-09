# Configuración central de la API.
# Las variables de entorno se cargan desde .env en desarrollo y desde el
# entorno del sistema en producción.

import os
from dotenv import load_dotenv

# Carga variables definidas en `.env` si el archivo existe.
load_dotenv()


class Config:
    # Valores de configuración consumidos por Flask y los módulos propios.
    # Conexión a MySQL. Los valores por defecto facilitan el entorno local.
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{os.getenv('DB_USER', 'root')}:"
        f"{os.getenv('DB_PASSWORD', '')}@"
        f"{os.getenv('DB_HOST', 'localhost')}/"
        f"{os.getenv('DB_NAME', 'stress_detector')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Zona horaria usada para guardar fechas de mediciones.
    APP_TIMEZONE = os.getenv('APP_TIMEZONE', 'America/Guayaquil')

    # Secreto y duración de los tokens JWT.
    JWT_SECRET = os.getenv('JWT_SECRET')
    JWT_EXPIRY_HOURS = 24

    # Reglas de bloqueo temporal ante intentos fallidos de inicio de sesión.
    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_MINUTES = 15
