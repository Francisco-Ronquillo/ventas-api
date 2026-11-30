"""Pruebas del núcleo común (aplican a ambas variantes)."""
from helpers import auth_headers, make_client, seed


def test_health_indica_variante_basica():
    client = make_client("basic")
    data = client.get("/health").get_json()
    assert data["status"] == "ok"
    assert data["variant"] == "basic"


def test_registro_y_login_devuelven_token():
    client = make_client("basic")
    headers = auth_headers(client)
    assert headers["Authorization"].startswith("Bearer ")


def test_login_con_credenciales_incorrectas_falla():
    client = make_client("basic")
    auth_headers(client)
    resp = client.post("/auth/login", json={"username": "ana", "password": "mala-clave"})
    assert resp.status_code == 401


def test_endpoints_protegidos_exigen_token():
    client = make_client("basic")
    assert client.get("/productos").status_code == 401


def test_crear_y_listar_productos():
    client = make_client("basic")
    headers = auth_headers(client)
    resp = client.post("/productos", json={"nombre": "Mouse", "precio": 15.5, "stock": 10}, headers=headers)
    assert resp.status_code == 201
    lista = client.get("/productos", headers=headers).get_json()
    assert len(lista) == 1
    assert lista[0]["nombre"] == "Mouse"


def test_producto_con_precio_negativo_es_rechazado():
    client = make_client("basic")
    headers = auth_headers(client)
    resp = client.post("/productos", json={"nombre": "X", "precio": -1, "stock": 1}, headers=headers)
    assert resp.status_code == 400


def test_venta_calcula_total_y_descuenta_stock():
    client = make_client("basic")
    headers = auth_headers(client)
    producto_id, cliente_id = seed(client, headers, precio=10.0, stock=5)
    resp = client.post(
        "/ventas", json={"producto_id": producto_id, "cliente_id": cliente_id, "cantidad": 3}, headers=headers
    )
    assert resp.status_code == 201
    assert resp.get_json()["total"] == 30.0
    assert client.get(f"/productos/{producto_id}", headers=headers).get_json()["stock"] == 2


def test_venta_con_stock_insuficiente_falla():
    client = make_client("basic")
    headers = auth_headers(client)
    producto_id, cliente_id = seed(client, headers, stock=2)
    resp = client.post(
        "/ventas", json={"producto_id": producto_id, "cliente_id": cliente_id, "cantidad": 9}, headers=headers
    )
    assert resp.status_code == 400
