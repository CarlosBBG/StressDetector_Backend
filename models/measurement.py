# Modelos de mediciones de estrés y resultados por ventana.

from models import db
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from flask import current_app


def local_timestamp_now():
    # Devuelve la fecha y hora local según la zona horaria configurada.
    # Se guarda sin `tzinfo` porque MySQL `DATETIME` no conserva zona horaria.
    tz_name = current_app.config.get('APP_TIMEZONE', 'UTC')
    try:
        tz = ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        # Si la zona configurada no existe, se usa UTC como respaldo seguro.
        tz = ZoneInfo('UTC')
    return datetime.now(tz).replace(tzinfo=None)


class Measurement(db.Model):
    # Resumen de una medición generada por el análisis de estrés.
    __tablename__ = 'measurements'
    id                   = db.Column(db.Integer, primary_key=True)
    user_id              = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    timestamp            = db.Column(db.DateTime, default=local_timestamp_now)
    file_name            = db.Column(db.String(255))
    probability          = db.Column(db.Float, nullable=False)
    probability_median   = db.Column(db.Float, nullable=False)
    probability_min      = db.Column(db.Float, nullable=False)
    probability_max      = db.Column(db.Float, nullable=False)
    probability_std      = db.Column(db.Float, nullable=False)
    label                = db.Column(db.String(10), nullable=False)
    is_stressed          = db.Column(db.Boolean, nullable=False)
    stress_level         = db.Column(db.String(20), nullable=False)
    stress_pattern       = db.Column(db.String(50))
    total_windows        = db.Column(db.Integer, nullable=False)
    stressed_windows     = db.Column(db.Integer, nullable=False)
    stress_percentage    = db.Column(db.Float, nullable=False)
    windows_rejected     = db.Column(db.Integer, default=0)
    duplicates_detected  = db.Column(db.Integer, default=0)
    segments_used        = db.Column(db.Integer, nullable=False)
    total_duration_s     = db.Column(db.Float, nullable=False)
    processing_time_ms   = db.Column(db.BigInteger, nullable=False)
    quality_score        = db.Column(db.Float, nullable=False)
    hr_bpm               = db.Column(db.Float)
    hr_ecg_bpm           = db.Column(db.Float)
    hr_bvp_bpm           = db.Column(db.Float)
    rmssd                = db.Column(db.Float)
    sdnn                 = db.Column(db.Float)
    pnn50                = db.Column(db.Float)
    num_peaks_ecg        = db.Column(db.Integer)
    num_peaks_bvp        = db.Column(db.Integer)
    user                 = db.relationship('User', back_populates='measurements')
    windows              = db.relationship('WindowResult', back_populates='measurement',
                                           cascade='all, delete-orphan', lazy='dynamic')

    def to_summary_dict(self):
        # Devuelve la versión compacta usada en listados.
        return {
            'id': self.id, 'timestamp': self.timestamp.isoformat(),
            'label': self.label, 'stress_level': self.stress_level,
            'probability': self.probability, 'is_stressed': self.is_stressed,
            'hr_bpm': self.hr_bpm, 'total_duration_s': self.total_duration_s,
            'file_name': self.file_name
        }

    def to_full_dict(self):
        # Devuelve la medición completa, incluyendo resultados por ventana.
        d = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        d['timestamp'] = self.timestamp.isoformat()
        d['window_results'] = [
            {'segment_id': w.segment_id, 'window_index': w.window_index,
             'start_s': w.start_s, 'probability': w.probability,
             'is_stressed': w.is_stressed}
            for w in self.windows
        ]
        return d


class WindowResult(db.Model):
    # Resultado individual de una ventana dentro de una medición.
    __tablename__ = 'window_results'
    id             = db.Column(db.Integer, primary_key=True)
    measurement_id = db.Column(db.Integer, db.ForeignKey('measurements.id'), nullable=False)
    segment_id     = db.Column(db.Integer, nullable=False)
    window_index   = db.Column(db.Integer, nullable=False)
    start_s        = db.Column(db.Float, nullable=False)
    probability    = db.Column(db.Float, nullable=False)
    is_stressed    = db.Column(db.Boolean, nullable=False)
    measurement    = db.relationship('Measurement', back_populates='windows')
