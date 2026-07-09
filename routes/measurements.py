# Endpoints para guardar, listar, consultar y eliminar mediciones.

from flask import Blueprint, request, jsonify, g
from models import db
from models.measurement import Measurement, WindowResult
from utils.jwt_helper import decode_token
import jwt
import functools

meas_bp = Blueprint('measurements', __name__, url_prefix='/api/measurements')


def require_auth(f):
    # Protege rutas que requieren un token JWT válido.
    # Cuando el token es correcto, deja el ID del usuario en `g.user_id` para
    # que los endpoints filtren los datos por dueño.
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization', '')
        if not auth.startswith('Bearer '):
            return jsonify({'error': 'Token requerido'}), 401
        try:
            payload = decode_token(auth.split(' ')[1])
            g.user_id = payload['sub']
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expirado'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Token inválido'}), 401
        return f(*args, **kwargs)
    return decorated


@meas_bp.route('', methods=['POST'])
@require_auth
def save_measurement():
    # Guarda una medición completa con sus resultados por ventana.
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'JSON requerido'}), 400

    try:
        # Primero se guarda el resumen de la medición.
        m = Measurement(
            user_id            = g.user_id,
            file_name          = data.get('file_name'),
            probability        = float(data['probability']),
            probability_median = float(data['probability_median']),
            probability_min    = float(data['probability_min']),
            probability_max    = float(data['probability_max']),
            probability_std    = float(data['probability_std']),
            label              = str(data['label'])[:10],
            is_stressed        = bool(data['is_stressed']),
            stress_level       = str(data['stress_level'])[:20],
            stress_pattern     = str(data.get('stress_pattern', ''))[:50],
            total_windows      = int(data['total_windows']),
            stressed_windows   = int(data['stressed_windows']),
            stress_percentage  = float(data['stress_percentage']),
            windows_rejected   = int(data.get('windows_rejected', 0)),
            duplicates_detected= int(data.get('duplicates_detected', 0)),
            segments_used      = int(data['segments_used']),
            total_duration_s   = float(data['total_duration_s']),
            processing_time_ms = int(data['processing_time_ms']),
            quality_score      = float(data['quality_score']),
            hr_bpm             = data.get('hr_bpm'),
            hr_ecg_bpm         = data.get('hr_ecg_bpm'),
            hr_bvp_bpm         = data.get('hr_bvp_bpm'),
            rmssd              = data.get('rmssd'),
            sdnn               = data.get('sdnn'),
            pnn50              = data.get('pnn50'),
            num_peaks_ecg      = data.get('num_peaks_ecg'),
            num_peaks_bvp      = data.get('num_peaks_bvp'),
        )
        db.session.add(m)
        db.session.flush()

        # Luego se guardan las ventanas asociadas usando el ID recién asignado.
        for wr in data.get('window_results', []):
            db.session.add(WindowResult(
                measurement_id = m.id,
                segment_id     = int(wr['segment_id']),
                window_index   = int(wr['window_index']),
                start_s        = float(wr['start_s']),
                probability    = float(wr['probability']),
                is_stressed    = bool(wr['is_stressed'])
            ))

        db.session.commit()
        return jsonify({'message': 'Guardado', 'id': m.id}), 201

    except (KeyError, ValueError, TypeError) as e:
        # Si los datos vienen incompletos o con tipos inválidos, no se guarda nada.
        db.session.rollback()
        return jsonify({'error': f'Datos inválidos: {str(e)}'}), 400


@meas_bp.route('', methods=['GET'])
@require_auth
def list_measurements():
    # Lista mediciones del usuario autenticado con paginación.
    page  = request.args.get('page', 1, type=int)
    limit = min(request.args.get('limit', 20, type=int), 100)

    query = (Measurement.query
             .filter_by(user_id=g.user_id)
             .order_by(Measurement.timestamp.desc())
             .paginate(page=page, per_page=limit, error_out=False))

    return jsonify({
        'measurements': [m.to_summary_dict() for m in query.items],
        'total':  query.total,
        'pages':  query.pages,
        'page':   page
    }), 200


@meas_bp.route('/<int:meas_id>', methods=['GET'])
@require_auth
def get_measurement(meas_id):
    # Devuelve una medición específica solo si pertenece al usuario actual.
    m = Measurement.query.filter_by(id=meas_id, user_id=g.user_id).first()
    if not m:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(m.to_full_dict()), 200


@meas_bp.route('/<int:meas_id>', methods=['DELETE'])
@require_auth
def delete_measurement(meas_id):
    # Elimina una medición del usuario actual junto con sus ventanas.
    m = Measurement.query.filter_by(id=meas_id, user_id=g.user_id).first()
    if not m:
        return jsonify({'error': 'No encontrado'}), 404
    db.session.delete(m)
    db.session.commit()
    return jsonify({'message': 'Eliminado'}), 200
