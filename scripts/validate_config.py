"""Valida todos los archivos config/*.json. Pensado para ejecutarse en el CI."""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app.features import CONFIG_DIR, validate_features  # noqa: E402


def main():
    files = sorted(glob.glob(os.path.join(CONFIG_DIR, "*.json")))
    if not files:
        print("No se encontraron archivos de configuración")
        return 1
    failed = False
    for path in files:
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            errors = validate_features(json.load(f))
        if errors:
            failed = True
            print(f"[ERROR] {name}")
            for e in errors:
                print(f"   - {e}")
        else:
            print(f"[OK]    {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
