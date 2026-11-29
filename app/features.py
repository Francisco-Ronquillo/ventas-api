"""Gestión de la variabilidad: carga y validación de feature flags."""
import json
import os

CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")

# Características opcionales (las obligatorias siempre están activas).
OPTIONAL_FEATURES = ("reportes", "descuentos", "exportacion")

# Restricciones del modelo de características: clave requiere valor.
REQUIRES = {"exportacion": "reportes"}


def validate_features(features):
    """Devuelve una lista de errores (vacía si la configuración es válida)."""
    errors = []
    for name in OPTIONAL_FEATURES:
        if name not in features:
            errors.append(f"Falta la característica '{name}'")
        elif not isinstance(features[name], bool):
            errors.append(f"'{name}' debe ser true o false")
    for name in features:
        if name not in OPTIONAL_FEATURES:
            errors.append(f"Característica desconocida: '{name}'")
    if not errors:
        for feature, needed in REQUIRES.items():
            if features[feature] and not features[needed]:
                errors.append(f"'{feature}' requiere que '{needed}' esté activa")
    return errors


def load_features(variant):
    path = os.path.join(CONFIG_DIR, f"{variant}.json")
    if not os.path.isfile(path):
        raise ValueError(f"Variante desconocida: '{variant}'")
    with open(path, encoding="utf-8") as f:
        features = json.load(f)
    errors = validate_features(features)
    if errors:
        raise ValueError(f"Configuración inválida para '{variant}': {'; '.join(errors)}")
    return features
