# Customers API

API REST para registrar clientes, consultarlos y cambiar su estado. Usa Python 3.11+, FastAPI, Pydantic v2 con EmailStr, SQLAlchemy 2.0, SQLite y Uvicorn. La suite usa pytest y el TestClient de FastAPI con httpx.

## Instalación local

Abre una terminal en la raíz de `customers-api`, donde está `requirements.txt`. Comprueba que `python --version` indique 3.11 o superior. El proyecto se verificó con Python 3.13.2.

1. Crea el entorno virtual.

   ```sh
   python -m venv .venv
   ```

2. Actívalo en Windows con PowerShell.

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   En macOS o Linux con Bash usa `source .venv/bin/activate`.

3. Instala las versiones fijadas.

   ```sh
   python -m pip install -r requirements.txt
   ```

4. Inicia el servidor de desarrollo.

   ```sh
   uvicorn app.main:app --reload
   ```

Al arrancar se crean las tablas que falten en `./customers.db`. Abre [Swagger UI](http://127.0.0.1:8000/docs) para explorar los contratos. Detén el servidor con Ctrl+C.

## Pruebas

Desde la raíz con el entorno activo, ejecuta lo siguiente. El servidor puede estar apagado.

```sh
pytest -v
```

Cada prueba usa una base SQLite en memoria. El fixture sustituye tanto el motor del arranque como la dependencia `get_db`. Con `StaticPool`, las sesiones de una misma prueba comparten la conexión que contiene las tablas. El motor se descarta al cerrar TestClient.

## Probar la API con curl

Con el servidor en marcha, abre otra terminal en Bash o PowerShell 7.3+. Los ejemplos suponen una base vacía. Si ya tienes datos, usa un correo nuevo y reemplaza el ID `1` por el que devuelva el alta.

```sh
# Comprobar que la API responde
curl -i http://127.0.0.1:8000/health

# Registrar a Juan. El estado inicial será PENDING.
curl -i -X POST http://127.0.0.1:8000/customers -H "Content-Type: application/json" -d '{"name":"  Juan Pérez  ","email":"Juan@Example.com"}'

# Listar clientes y consultar el primero por ID
curl -i http://127.0.0.1:8000/customers
curl -i http://127.0.0.1:8000/customers/1

# Activar al cliente
curl -i -X PATCH http://127.0.0.1:8000/customers/1/status -H "Content-Type: application/json" -d '{"status":"ACTIVE"}'

# Listar solo los clientes activos
curl -i "http://127.0.0.1:8000/customers?status=ACTIVE"
```

## Decisiones técnicas

- **Responsabilidades.** Los routers reciben solicitudes y delegan en el servicio. Pydantic valida los datos de entrada y salida. El servicio aplica `.strip()` al nombre, convierte el correo a minúsculas y controla las transacciones. Los manejadores de FastAPI traducen los errores de dominio a HTTP.
- **Persistencia.** SQLite permite ejecutar el ejercicio localmente sin otro servicio. El ID entero usa la generación automática de `INTEGER PRIMARY KEY`, suficiente para una única base y eficiente para búsquedas y desempates.
- **Unicidad.** La consulta previa detecta los duplicados habituales. Si otro registro se confirma entre la consulta y la inserción, la restricción `UNIQUE` protege el correo. Ante `IntegrityError` se revierte la transacción. Solo la violación de unicidad se traduce a un conflicto.
- **Estado y fechas.** El alta acepta únicamente `name` y `email`. La base asigna `PENDING`. El PATCH permite `ACTIVE`, `PENDING` o `BLOCKED`. Las fechas se generan en UTC y la respuesta conserva esa zona en ISO 8601, incluso cuando SQLite devuelve una fecha sin zona. El listado ordena por `created_at DESC, id DESC`.
- **Desarrollo local.** CORS permite orígenes HTTP de `localhost` y `127.0.0.1`. El endpoint de salud comprueba que el proceso responde.

| Código HTTP | Cuándo se devuelve |
| --- | --- |
| 201 | Alta confirmada |
| 200 | Consulta, actualización o comprobación de salud correcta |
| 404 | El ID solicitado no existe |
| 409 | El correo ya está registrado |
| 422 | El cuerpo, el ID o el filtro no cumplen el contrato |
