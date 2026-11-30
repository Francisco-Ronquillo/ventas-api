"""Pruebas de variabilidad: qué ofrece cada variante."""
from helpers import auth_headers, make_client, seed


def _venta(client, headers, producto_id, cliente_id, cantidad=2, codigo=None):
    body = {"producto_id": producto_id, "cliente_id": cliente_id, "cantidad": cantidad}
    if codigo:
        body["codigo_descuento"] = codigo
    return client.post("/ventas", json=body, headers=headers)


def test_basica_no_expone_reportes_ni_exportacion_ni_descuentos():
    client = make_client("basic")
    headers = auth_headers(client)
    assert client.get("/reportes/resumen", headers=headers).status_code == 404
    assert client.get("/reportes/exportar", headers=headers).status_code == 404
    assert client.get("/descuentos", headers=headers).status_code == 404


def test_basica_rechaza_codigo_de_descuento_en_venta():
    client = make_client("basic")
    headers = auth_headers(client)
    producto_id, cliente_id = seed(client, headers)
    resp = _venta(client, headers, producto_id, cliente_id, codigo="PROMO10")
    assert resp.status_code == 403


def test_premium_health_muestra_features_activas():
    client = make_client("premium")
    data = client.get("/health").get_json()
    assert data["variant"] == "premium"
    assert data["features"] == {"reportes": True, "descuentos": True, "exportacion": True}


def test_premium_aplica_descuento():
    client = make_client("premium")
    headers = auth_headers(client)
    producto_id, cliente_id = seed(client, headers, precio=100.0, stock=5)
    client.post("/descuentos", json={"codigo": "PROMO10", "porcentaje": 10}, headers=headers)
    resp = _venta(client, headers, producto_id, cliente_id, cantidad=2, codigo="PROMO10")
    venta = resp.get_json()
    assert resp.status_code == 201
    assert venta["subtotal"] == 200.0
    assert venta["descuento"] == 20.0
    assert venta["total"] == 180.0


def test_premium_resumen_de_reportes():
    client = make_client("premium")
    headers = auth_headers(client)
    producto_id, cliente_id = seed(client, headers, precio=10.0, stock=10)
    _venta(client, headers, producto_id, cliente_id, cantidad=3)
    resumen = client.get("/reportes/resumen", headers=headers).get_json()
    assert resumen["total_ventas"] == 1
    assert resumen["ingresos_totales"] == 30.0
    assert resumen["producto_mas_vendido"]["nombre"] == "Teclado"


def test_premium_exporta_csv():
    client = make_client("premium")
    headers = auth_headers(client)
    producto_id, cliente_id = seed(client, headers)
    _venta(client, headers, producto_id, cliente_id, cantidad=1)
    resp = client.get("/reportes/exportar", headers=headers)
    assert resp.status_code == 200
    assert resp.mimetype == "text/csv"
    lineas = resp.get_data(as_text=True).strip().splitlines()
    assert lineas[0].startswith("id,producto,cliente")
    assert len(lineas) == 2
