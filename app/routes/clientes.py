import sqlite3

from flask import Blueprint, jsonify, request

from ..auth import login_required
from ..db import get_db

bp = Blueprint("clientes", __name__, url_prefix="/clientes")


def _validar(data):
    nombre, email = data.get("nombre"), data.get("email")
    if not isinstance(nombre, str) or not nombre.strip():
        return "'nombre' es obligatorio"
    if email is not None and (not isinstance(email, str) or "@" not in email):
        return "'email' no es válido"
    return None


def _get(cliente_id):
    row = get_db().execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,)).fetchone()
    return dict(row) if row else None


@bp.post("")
@login_required
def crear():
    data = request.get_json(silent=True) or {}
    error = _validar(data)
    if error:
        return jsonify(error=error), 400
    db = get_db()
    cur = db.execute(
        "INSERT INTO clientes (nombre, email) VALUES (?, ?)",
        (data["nombre"].strip(), data.get("email")),
    )
    db.commit()
    return jsonify(_get(cur.lastrowid)), 201


@bp.get("")
@login_required
def listar():
    rows = get_db().execute("SELECT * FROM clientes ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/<int:cliente_id>")
@login_required
def obtener(cliente_id):
    cliente = _get(cliente_id)
    if cliente is None:
        return jsonify(error="Cliente no encontrado"), 404
    return jsonify(cliente)


@bp.put("/<int:cliente_id>")
@login_required
def actualizar(cliente_id):
    if _get(cliente_id) is None:
        return jsonify(error="Cliente no encontrado"), 404
    data = request.get_json(silent=True) or {}
    error = _validar(data)
    if error:
        return jsonify(error=error), 400
    db = get_db()
    db.execute(
        "UPDATE clientes SET nombre = ?, email = ? WHERE id = ?",
        (data["nombre"].strip(), data.get("email"), cliente_id),
    )
    db.commit()
    return jsonify(_get(cliente_id))


@bp.delete("/<int:cliente_id>")
@login_required
def eliminar(cliente_id):
    if _get(cliente_id) is None:
        return jsonify(error="Cliente no encontrado"), 404
    db = get_db()
    try:
        db.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="No se puede eliminar: el cliente tiene ventas asociadas"), 409
    return "", 204
