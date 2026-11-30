"""Pruebas de validación de las configuraciones de variantes."""
import glob
import json
import os

import pytest

from app.features import CONFIG_DIR, load_features, validate_features


def test_todas_las_configuraciones_del_repositorio_son_validas():
    archivos = glob.glob(os.path.join(CONFIG_DIR, "*.json"))
    assert archivos, "No hay archivos de configuración"
    for ruta in archivos:
        with open(ruta, encoding="utf-8") as f:
            assert validate_features(json.load(f)) == [], ruta


def test_exportacion_sin_reportes_es_invalida():
    errores = validate_features({"reportes": False, "descuentos": False, "exportacion": True})
    assert any("exportacion" in e for e in errores)


def test_configuracion_con_caracteristica_desconocida_o_faltante_es_invalida():
    assert validate_features({"reportes": True, "descuentos": True, "exportacion": True, "magia": True})
    assert validate_features({"reportes": True})


def test_variante_desconocida_lanza_error():
    with pytest.raises(ValueError):
        load_features("inexistente")
