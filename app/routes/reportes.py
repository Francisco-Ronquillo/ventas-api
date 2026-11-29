from flask import Blueprint, jsonify

from ..auth import login_required
from ..db import get_db

bp = Blueprint("reportes", __name__, url_prefix="/reportes")


@bp.get("/resumen")
@login_required
def resumen():
    db = get_db()
    totales = db.execute(
        "SELECT COUNT(*) AS n, COALESCE(SUM(total), 0) AS ingresos, "
        "COALESCE(SUM(descuento), 0) AS descuentos FROM ventas"
    ).fetchone()
    top = db.execute(
        "SELECT p.nombre AS nombre, SUM(v.cantidad) AS unidades FROM ventas v "
        "JOIN productos p ON p.id = v.producto_id GROUP BY p.id ORDER BY unidades DESC LIMIT 1"
    ).fetchone()
    return jsonify(
        total_ventas=totales["n"],
        ingresos_totales=round(totales["ingresos"], 2),
        descuentos_otorgados=round(totales["descuentos"], 2),
        producto_mas_vendido=dict(top) if top else None,
    )
