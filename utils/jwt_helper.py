# Funciones auxiliares para crear y validar tokens JWT.

import jwt
import datetime
from config import Config


def generate_token(user_id: int) -> str:
    # Crea un token JWT para un usuario.
    # El token incluye el ID del usuario, la fecha de emisión y la expiración.
    payload = {
        'sub': user_id,
        'iat': datetime.datetime.utcnow(),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=Config.JWT_EXPIRY_HOURS)
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm='HS256')


def decode_token(token: str) -> dict:
    # Lee y valida un token JWT.
    # Si el token es válido, devuelve su contenido. Si no, PyJWT lanza una
    # excepción que las rutas convierten en una respuesta HTTP.
    return jwt.decode(token, Config.JWT_SECRET, algorithms=['HS256'])
