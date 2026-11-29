from flask import Blueprint, current_app, jsonify, request

from ..auth import login_required
from ..db import get_db

bp = Blueprint("ventas", __name__, url_prefix="/ventas")


@bp.post("")
@login_required
def crear():
    data = request.get_json(silent=True) or {}
    cantidad = data.get("cantidad")
    if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad <= 0:
        return jsonify(error="'cantidad' debe ser un entero mayor a 0"), 400

    codigo = data.get("codigo_descuento")
    if codigo and not current_app.config["FEATURES"]["descuentos"]:
        return jsonify(error="Los descuentos no están disponibles en esta variante"), 403

    db = get_db()
    producto = db.execute("SELECT * FROM productos WHERE id = ?", (data.get("producto_id"),)).fetchone()
    if producto is None:
        return jsonify(error="Producto no encontrado"), 404
    cliente = db.execute("SELECT * FROM clientes WHERE id = ?", (data.get("cliente_id"),)).fetchone()
    if cliente is None:
        return jsonify(error="Cliente no encontrado"), 404
    if producto["stock"] < cantidad:
        return jsonify(error="Stock insuficiente", stock_disponible=producto["stock"]), 400

    subtotal = round(producto["precio"] * cantidad, 2)
    descuento = 0.0
    if codigo:
        d = db.execute("SELECT * FROM descuentos WHERE codigo = ?", (codigo,)).fetchone()
        if d is None:
            return jsonify(error="Código de descuento inválido"), 400
        descuento = round(subtotal * d["porcentaje"] / 100, 2)
    total = round(subtotal - descuento, 2)

    cur = db.execute(
        "INSERT INTO ventas (producto_id, cliente_id, cantidad, subtotal, descuento, total, codigo_descuento) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (producto["id"], cliente["id"], cantidad, subtotal, descuento, total, codigo or None),
    )
    db.execute("UPDATE productos SET stock = stock - ? WHERE id = ?", (cantidad, producto["id"]))
    db.commit()
    venta = db.execute("SELECT * FROM ventas WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(dict(venta)), 201


@bp.get("")
@login_required
def listar():
    rows = get_db().execute("SELECT * FROM ventas ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/<int:venta_id>")
@login_required
def obtener(venta_id):
    row = get_db().execute("SELECT * FROM ventas WHERE id = ?", (venta_id,)).fetchone()
    if row is None:
        return jsonify(error="Venta no encontrada"), 404
    return jsonify(dict(row))
