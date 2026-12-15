from flask import Blueprint , jsonify


bp=Blueprint("pos_api", __name__, url_prefix='/api/v1')


@bp.route('/health')
def health():
    return jsonify({"status":"up"}),200