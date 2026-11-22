# Tienda de cómics

Aplicación Django para administrar editoriales y cómics y recibir reservas públicas de retiro.

## Requisitos

- Python 3.13 o compatible
- pip

## Instalación

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

El catálogo estará en `http://127.0.0.1:8000/` y el panel en `http://127.0.0.1:8000/admin/`.

## Usuarios de prueba

| Usuario | Contraseña | Tipo |
|---|---|---|
| admin | Inacap.2026 | Superusuario |
| tienda | Inacap.2026 | Grupo Tienda |

Los datos de prueba incluyen 3 editoriales, 6 cómics, portadas, usuarios y reservas.
