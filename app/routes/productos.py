import sqlite3

from flask import Blueprint, jsonify, request

from ..auth import login_required
from ..db import get_db

bp = Blueprint("productos", __name__, url_prefix="/productos")


def _validar(data):
    nombre, precio, stock = data.get("nombre"), data.get("precio"), data.get("stock")
    if not isinstance(nombre, str) or not nombre.strip():
        return "'nombre' es obligatorio"
    if isinstance(precio, bool) or not isinstance(precio, (int, float)) or precio < 0:
        return "'precio' debe ser un número mayor o igual a 0"
    if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
        return "'stock' debe ser un entero mayor o igual a 0"
    return None


def _get(producto_id):
    row = get_db().execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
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
        "INSERT INTO productos (nombre, precio, stock) VALUES (?, ?, ?)",
        (data["nombre"].strip(), data["precio"], data["stock"]),
    )
    db.commit()
    return jsonify(_get(cur.lastrowid)), 201


@bp.get("")
@login_required
def listar():
    rows = get_db().execute("SELECT * FROM productos ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/<int:producto_id>")
@login_required
def obtener(producto_id):
    producto = _get(producto_id)
    if producto is None:
        return jsonify(error="Producto no encontrado"), 404
    return jsonify(producto)


@bp.put("/<int:producto_id>")
@login_required
def actualizar(producto_id):
    if _get(producto_id) is None:
        return jsonify(error="Producto no encontrado"), 404
    data = request.get_json(silent=True) or {}
    error = _validar(data)
    if error:
        return jsonify(error=error), 400
    db = get_db()
    db.execute(
        "UPDATE productos SET nombre = ?, precio = ?, stock = ? WHERE id = ?",
        (data["nombre"].strip(), data["precio"], data["stock"], producto_id),
    )
    db.commit()
    return jsonify(_get(producto_id))


@bp.delete("/<int:producto_id>")
@login_required
def eliminar(producto_id):
    if _get(producto_id) is None:
        return jsonify(error="Producto no encontrado"), 404
    db = get_db()
    try:
        db.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="No se puede eliminar: el producto tiene ventas asociadas"), 409
    return "", 204
