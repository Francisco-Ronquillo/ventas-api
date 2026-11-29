import os
import tempfile

from app import create_app


def make_client(variant):
    """Crea un cliente de pruebas con base de datos temporal para la variante dada."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    app = create_app({"TESTING": True, "DATABASE": path, "APP_VARIANT": variant, "SECRET_KEY": "test"})
    return app.test_client()


def auth_headers(client, username="ana", password="secreto123"):
    client.post("/auth/register", json={"username": username, "password": password})
    token = client.post("/auth/login", json={"username": username, "password": password}).get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def seed(client, headers, precio=10.0, stock=5):
    """Crea un producto y un cliente; devuelve sus ids."""
    p = client.post("/productos", json={"nombre": "Teclado", "precio": precio, "stock": stock}, headers=headers)
    c = client.post("/clientes", json={"nombre": "Luis", "email": "luis@mail.com"}, headers=headers)
    return p.get_json()["id"], c.get_json()["id"]
