# API de Ventas — Variantes Básica y Premium

API REST en Flask con **una sola base de código** y dos variantes del producto,
controladas por la variable de entorno `APP_VARIANT` y los archivos `config/*.json`.

| Característica | Básica | Premium |
|---|:--:|:--:|
| Login, productos, clientes y ventas (núcleo) | Sí | Sí |
| Reportes estadísticos (`/reportes/resumen`) | No | Sí |
| Descuentos (`/descuentos`, `codigo_descuento` en ventas) | No | Sí |
| Exportación de reportes (`/reportes/exportar`, CSV) | No | Sí |

## Ejecutar en local

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Variante básica (por defecto)
python -m flask --app wsgi run

# Variante premium
APP_VARIANT=premium python -m flask --app wsgi run        # Windows PowerShell: $env:APP_VARIANT="premium"; python -m flask --app wsgi run
```

La API queda en `http://localhost:5000`. Abre `/health` para ver qué variante corre.

## Pruebas y validación de configuración

```bash
python scripts/validate_config.py
pytest -v
```

## Probar con Postman

1. Importa `postman/ventas-api.postman_collection.json`.
2. Ejecuta en orden: **Registrar usuario → Login** (guarda el token solo) → **Crear producto → Crear cliente** (guardan los ids solos) → **Crear venta**.
3. La carpeta *5. Solo PREMIUM* debe responder 404/403 con `APP_VARIANT=basic` y funcionar con `premium`.
4. Para el despliegue, cambia la variable `base_url` de la colección por la URL de Render.

## Endpoints

| Método | Ruta | Auth | Variante |
|---|---|:--:|---|
| GET | `/health` | No | Ambas |
| POST | `/auth/register`, `/auth/login` | No | Ambas |
| POST/GET | `/productos`, `/clientes` | Sí | Ambas |
| GET/PUT/DELETE | `/productos/<id>`, `/clientes/<id>` | Sí | Ambas |
| POST/GET | `/ventas`, GET `/ventas/<id>` | Sí | Ambas |
| POST/GET | `/descuentos` | Sí | Premium |
| GET | `/reportes/resumen` | Sí | Premium |
| GET | `/reportes/exportar` | Sí | Premium |

Autenticación: `Authorization: Bearer <token>` (el token sale de `/auth/login`).

## Despliegue en Render

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn wsgi:app`
- **Variables de entorno:** `APP_VARIANT` (`basic` o `premium`) y `SECRET_KEY` (una cadena larga y aleatoria).
- Un servicio por variante, ambos desde este mismo repositorio.
- El plan gratuito tiene disco efímero: la base SQLite se reinicia en cada despliegue o reinicio. Es suficiente para la práctica; regístrate y crea datos de nuevo antes de la demo.
