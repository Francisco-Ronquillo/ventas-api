import os

from flask import Flask, jsonify

from . import db
from .features import load_features

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["DATABASE"] = os.getenv("DATABASE_PATH", os.path.join(ROOT, "ventas.db"))
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-cambiar-en-produccion")
    app.config["APP_VARIANT"] = os.getenv("APP_VARIANT", "basic")
    if test_config:
        app.config.update(test_config)

    # Variabilidad: los flags salen del archivo config/<variante>.json
    features = load_features(app.config["APP_VARIANT"])
    app.config["FEATURES"] = features

    db.init_app(app)

    # Características obligatorias (núcleo común a todas las variantes)
    from .routes import auth_routes, clientes, productos, ventas

    for module in (auth_routes, productos, clientes, ventas):
        app.register_blueprint(module.bp)

    # Características opcionales: solo se registran si su flag está activo
    if features["reportes"]:
        from .routes import reportes
        app.register_blueprint(reportes.bp)
    if features["descuentos"]:
        from .routes import descuentos
        app.register_blueprint(descuentos.bp)
    if features["exportacion"]:
        from .routes import exportacion
        app.register_blueprint(exportacion.bp)

    @app.get("/health")
    def health():
        return jsonify(status="ok", variant=app.config["APP_VARIANT"], features=features)

    return app
