import sqlite3

from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from ..auth import make_token
from ..db import get_db

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not username.strip():
        return jsonify(error="'username' es obligatorio"), 400
    if not isinstance(password, str) or len(password) < 6:
        return jsonify(error="'password' debe tener al menos 6 caracteres"), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO usuarios (username, password_hash) VALUES (?, ?)",
            (username.strip(), generate_password_hash(password)),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="El usuario ya existe"), 409
    return jsonify(id=cur.lastrowid, username=username.strip()), 201


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    user = get_db().execute(
        "SELECT * FROM usuarios WHERE username = ?", (data.get("username"),)
    ).fetchone()
    password = data.get("password")
    if user is None or not isinstance(password, str) or not check_password_hash(user["password_hash"], password):
        return jsonify(error="Credenciales inválidas"), 401
    return jsonify(token=make_token(user["id"]))
