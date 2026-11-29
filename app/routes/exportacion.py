import csv
import io

from flask import Blueprint, Response

from ..auth import login_required
from ..db import get_db

bp = Blueprint("exportacion", __name__, url_prefix="/reportes")


@bp.get("/exportar")
@login_required
def exportar():
    rows = get_db().execute(
        "SELECT v.id, p.nombre AS producto, c.nombre AS cliente, v.cantidad, "
        "v.subtotal, v.descuento, v.total, v.fecha FROM ventas v "
        "JOIN productos p ON p.id = v.producto_id "
        "JOIN clientes c ON c.id = v.cliente_id ORDER BY v.id"
    ).fetchall()
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "producto", "cliente", "cantidad", "subtotal", "descuento", "total", "fecha"])
    for r in rows:
        writer.writerow(list(r))
    return Response(
        buffer.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=reporte_ventas.csv"},
    )
