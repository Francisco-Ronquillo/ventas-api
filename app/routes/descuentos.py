import sqlite3

from flask import Blueprint, jsonify, request

from ..auth import login_required
from ..db import get_db

bp = Blueprint("descuentos", __name__, url_prefix="/descuentos")


@bp.post("")
@login_required
def crear():
    data = request.get_json(silent=True) or {}
    codigo, porcentaje = data.get("codigo"), data.get("porcentaje")
    if not isinstance(codigo, str) or not codigo.strip():
        return jsonify(error="'codigo' es obligatorio"), 400
    if isinstance(porcentaje, bool) or not isinstance(porcentaje, (int, float)) or not 0 < porcentaje <= 100:
        return jsonify(error="'porcentaje' debe estar entre 0 y 100"), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO descuentos (codigo, porcentaje) VALUES (?, ?)", (codigo.strip(), porcentaje)
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="El código ya existe"), 409
    return jsonify(id=cur.lastrowid, codigo=codigo.strip(), porcentaje=porcentaje), 201


@bp.get("")
@login_required
def listar():
    rows = get_db().execute("SELECT * FROM descuentos ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])
