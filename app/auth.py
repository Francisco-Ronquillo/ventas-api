from functools import wraps

from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from .db import get_db

TOKEN_MAX_AGE = 8 * 60 * 60  # 8 horas


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth-token")


def make_token(user_id):
    return _serializer().dumps({"uid": user_id})


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify(error="Token requerido"), 401
        try:
            data = _serializer().loads(header[7:], max_age=TOKEN_MAX_AGE)
        except SignatureExpired:
            return jsonify(error="Token expirado"), 401
        except BadSignature:
            return jsonify(error="Token inválido"), 401
        user = get_db().execute("SELECT id, username FROM usuarios WHERE id = ?", (data["uid"],)).fetchone()
        if user is None:
            return jsonify(error="Usuario no existe"), 401
        g.user = user
        return view(*args, **kwargs)

    return wrapped
