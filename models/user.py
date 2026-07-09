# Modelos de usuarios y credenciales.
# Se separan los datos públicos del usuario y los datos sensibles de acceso
# para mantener más clara la responsabilidad de cada tabla.

from models import db
import bcrypt
import datetime


class User(db.Model):
    # Datos principales del usuario registrado.
    # Contiene información de identificación y las relaciones hacia sus
    # credenciales y mediciones.
    __tablename__ = 'users'
    id               = db.Column(db.Integer, primary_key=True)
    cedula           = db.Column(db.String(10), unique=True, nullable=False)
    nombre           = db.Column(db.String(100), nullable=False)
    apellido         = db.Column(db.String(100), nullable=False)
    fecha_nacimiento = db.Column(db.Date, nullable=True)
    created_at       = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    credentials      = db.relationship('UserCredentials', uselist=False, back_populates='user')
    measurements     = db.relationship('Measurement', back_populates='user', lazy='dynamic')


class UserCredentials(db.Model):
    # Credenciales y controles de seguridad del usuario.
    # Guarda únicamente el hash de la contraseña, además del estado de bloqueo
    # temporal por intentos fallidos.
    __tablename__ = 'user_credentials'
    user_id         = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    password_hash   = db.Column(db.String(60), nullable=False)
    last_login      = db.Column(db.DateTime, nullable=True)
    failed_attempts = db.Column(db.SmallInteger, default=0)
    locked_until    = db.Column(db.DateTime, nullable=True)
    user            = db.relationship('User', back_populates='credentials')

    def set_password(self, plain: str):
        # Genera y guarda el hash de una contraseña.
        # La contraseña original no debe persistirse ni devolverse nunca.
        self.password_hash = bcrypt.hashpw(
            plain.encode('utf-8'), bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, plain: str) -> bool:
        # Comprueba si una contraseña coincide con el hash guardado.
        return bcrypt.checkpw(
            plain.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )
