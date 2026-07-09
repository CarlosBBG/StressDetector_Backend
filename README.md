# StressDetector Backend

API REST para autenticación de usuarios y gestión de mediciones de estrés.
Construida con Flask y MySQL, expone endpoints para registro, login y CRUD de
mediciones asociadas al usuario autenticado.

## Funcionalidades principales

- Registro e inicio de sesión con validación de cédula ecuatoriana.
- Seguridad con JWT y expiración configurable.
- Gestión de mediciones con resultados por ventana.
- Paginación de historial y acceso por usuario autenticado.
- Bloqueo temporal por intentos fallidos de login.

## Estructura del proyecto

```text
stress_api/
|-- .env.example
|-- app.py
|-- config.py
|-- requirements.txt
|-- schema.sql
|-- models/
|   |-- __init__.py
|   |-- measurement.py
|   `-- user.py
|-- routes/
|   |-- __init__.py
|   |-- auth.py
|   `-- measurements.py
`-- utils/
    |-- __init__.py
    |-- cedula_validator.py
    `-- jwt_helper.py
```

## Base de datos

El esquema está en [schema.sql](schema.sql). Crea:

- `users` y `user_credentials` para autenticación.
- `measurements` y `window_results` para resultados de estrés.

## Variables de entorno

Usa [.env.example](.env.example) como plantilla:

```text
DB_USER=usuario_mysql
DB_PASSWORD=contrasena_mysql
DB_HOST=host_mysql
DB_NAME=nombre_base_datos
APP_TIMEZONE=Region/Ciudad
JWT_SECRET=secreto_largo_y_aleatorio
```

## Endpoints

Prefijo base: `/api`

### Auth

- `POST /auth/register`
- `POST /auth/login`

### Measurements

Requieren JWT en el encabezado `Authorization: Bearer <token>`.

- `POST /measurements`
- `GET /measurements?page=1&limit=20`
- `GET /measurements/<id>`
- `DELETE /measurements/<id>`

## Ejecutar en local

1. Crear la base de datos con el script `schema.sql`.
2. Instalar dependencias:

```text
pip install -r requirements.txt
```

3. Copiar `.env.example` como `.env` y ajustar los valores.
4. Ejecutar la API:

```text
python app.py
```

La API queda disponible en `http://localhost:5000`.
