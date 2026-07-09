# Endpoints de registro e inicio de sesión.

from flask import Blueprint, request, jsonify
from models import db
from models.user import User, UserCredentials
from utils.cedula_validator import validate_cedula
from utils.jwt_helper import generate_token
import datetime
from config import Config

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    # Registra un nuevo usuario.
    # Crea el registro principal del usuario y sus credenciales en una
    # transacción para mantener los datos consistentes.
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'JSON requerido'}), 400

    # Datos principales recibidos desde el cliente.
    cedula   = data.get('cedula', '').strip()
    password = data.get('password', '')
    nombre   = data.get('nombre', '').strip()
    apellido = data.get('apellido', '').strip()
    fecha_nacimiento_str = data.get('fecha_nacimiento', '').strip()

    # Validaciones básicas antes de intentar guardar en base de datos.
    if not all([cedula, password, nombre, apellido]):
        return jsonify({'error': 'cedula, password, nombre y apellido son obligatorios'}), 400

    if not validate_cedula(cedula):
        return jsonify({'error': 'Cédula ecuatoriana inválida'}), 400

    if len(password) < 8:
        return jsonify({'error': 'La contraseña debe tener al menos 8 caracteres'}), 400

    # La fecha de nacimiento es opcional, pero si llega debe respetar el formato.
    fecha_nacimiento = None
    if fecha_nacimiento_str:
        try:
            fecha_nacimiento = datetime.datetime.strptime(fecha_nacimiento_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Formato de fecha inválido. Usa YYYY-MM-DD'}), 400

    # Evita registrar la misma cédula dos veces.
    if User.query.filter_by(cedula=cedula).first():
        return jsonify({'error': 'La cédula ya está registrada'}), 409

    user = User(cedula=cedula, nombre=nombre, apellido=apellido, fecha_nacimiento=fecha_nacimiento)
    db.session.add(user)
    # `flush` asigna el ID sin cerrar la transacción, necesario para credenciales.
    db.session.flush()

    # La contraseña nunca se guarda en texto plano; solo se persiste su hash.
    cred = UserCredentials(user_id=user.id)
    cred.set_password(password)
    db.session.add(cred)
    db.session.commit()

    return jsonify({
        'message': 'Usuario registrado exitosamente',
        'user_id': user.id
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    # Valida credenciales y devuelve un token JWT para consumir la API.
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'JSON requerido'}), 400

    cedula   = data.get('cedula', '').strip()
    password = data.get('password', '')

    if not cedula or not password:
        return jsonify({'error': 'cedula y password son obligatorios'}), 400

    user = User.query.filter_by(cedula=cedula).first()
    if not user or not user.credentials:
        # Mensaje genérico para no revelar si la cédula existe.
        return jsonify({'error': 'Credenciales incorrectas'}), 401

    cred = user.credentials

    # Revisa si la cuenta sigue bloqueada por intentos fallidos recientes.
    if cred.locked_until and datetime.datetime.utcnow() < cred.locked_until:
        remaining = int((cred.locked_until - datetime.datetime.utcnow()).total_seconds() / 60) + 1
        return jsonify({'error': f'Cuenta bloqueada. Intenta en {remaining} minutos'}), 423

    if not cred.check_password(password):
        # Suma un intento fallido y bloquea temporalmente al superar el límite.
        cred.failed_attempts += 1
        if cred.failed_attempts >= Config.MAX_FAILED_ATTEMPTS:
            cred.locked_until = (
                datetime.datetime.utcnow() +
                datetime.timedelta(minutes=Config.LOCKOUT_MINUTES)
            )
            cred.failed_attempts = 0
        db.session.commit()
        return jsonify({'error': 'Credenciales incorrectas'}), 401

    # Login exitoso: limpia contadores y registra la última fecha de acceso.
    cred.failed_attempts = 0
    cred.locked_until    = None
    cred.last_login      = datetime.datetime.utcnow()
    db.session.commit()

    token = generate_token(user.id)
    return jsonify({
        'token':    token,
        'user_id':  user.id,
        'nombre':   user.nombre,
        'apellido': user.apellido,
        'cedula':   user.cedula,
        'fecha_nacimiento': user.fecha_nacimiento.isoformat() if user.fecha_nacimiento else None
    }), 200
