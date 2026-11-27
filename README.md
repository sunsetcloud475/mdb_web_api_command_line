# MDB API

A lightweight HTTP API for working with Microsoft Access `.mdb` / `.accdb` databases using Python.

Use it to query, insert, update, or delete records in an Access database remotely using HTTP requests. It includes simple token-based authentication and is designed to be easy to run and use from scripts, command-line tools, or other applications.

## Features

- Lightweight Python API built with FastAPI
- Connects to Microsoft Access `.mdb` and `.accdb` databases using `pyodbc`
- Token-based authentication (client token must match the server token)
- List database tables
- Execute SQL queries
- Execute INSERT, UPDATE, DELETE, and other SQL statements
- Parameterized SQL queries
- Automatic interactive API documentation
- No frontend, ORM, user account system, or database migration required

## Requirements

- Python 3.9+
- Windows (recommended, for the Microsoft Access ODBC driver)
- Microsoft Access Database Engine / Access ODBC driver installed
- Python packages:
  - `fastapi`
  - `uvicorn`
  - `pyodbc`

> **Driver note:** Your Python installation and Access ODBC driver must have matching architectures (both 32-bit or both 64-bit).

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/mdb-api.git
cd mdb-api
```

Install dependencies:

```bash
pip install fastapi uvicorn pyodbc
```

Install the Microsoft Access Database Engine if the appropriate Access ODBC driver is not already installed.

## Configuration

Edit the settings near the top of `mdb_api.py`:

```python
DB_FILE = r"C:\database\mydb.mdb"

SERVER_TOKEN = "change-this-to-a-long-random-secret"
```

- `DB_FILE`: Full path to your `.mdb` or `.accdb` database.
- `SERVER_TOKEN`: Secret token required by API clients. Clients must send the same token.

**Change the example token before running the server.** Avoid committing a real secret to a public repository.

## Run the server

Start the API on localhost:

```bash
uvicorn mdb_api:app --host 127.0.0.1 --port 8000
```

To allow connections from other machines on your network:

```bash
uvicorn mdb_api:app --host 0.0.0.0 --port 8000
```

> Binding to `0.0.0.0` exposes the server on available network interfaces. Only do this on a trusted network and use suitable firewall rules. For access across untrusted networks, use HTTPS and additional security controls.

## API Authentication

Every API endpoint requires the server token in the HTTP `Authorization` header using the Bearer scheme:

```http
Authorization: Bearer change-this-to-a-long-random-secret
```

Requests without a token or with an incorrect token return `401 Unauthorized`.

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Check API/database connectivity |
| `GET` | `/tables` | List database tables |
| `POST` | `/query` | Execute a query and return rows |
| `POST` | `/execute` | Execute a SQL statement that modifies data |

Interactive API docs are available at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

The documentation pages also require authentication when protected by the API's global or route-level authentication configuration.

## Examples

Examples below use `curl`. Replace the token and server address with your own values.

### Check health

```bash
curl http://127.0.0.1:8000/health \
  -H "Authorization: Bearer change-this-to-a-long-random-secret"
```

### List tables

```bash
curl http://127.0.0.1:8000/tables \
  -H "Authorization: Bearer change-this-to-a-long-random-secret"
```

Example response:

```json
{
  "tables": ["Customers", "Orders", "Products"]
}
```

### Query records

The `/query` endpoint accepts SQL and optional parameters:

```bash
curl -X POST http://127.0.0.1:8000/query \
  -H "Authorization: Bearer change-this-to-a-long-random-secret" \
  -H "Content-Type: application/json" \
  -d '{
    "sql": "SELECT * FROM Customers WHERE ID = ?",
    "params": [12]
  }'
```

Example response:

```json
{
  "rows": [
    {
      "ID": 12,
      "Name": "Alice",
      "City": "Winnipeg"
    }
  ]
}
```

### Insert a record

```bash
curl -X POST http://127.0.0.1:8000/execute \
  -H "Authorization: Bearer change-this-to-a-long-random-secret" \
  -H "Content-Type: application/json" \
  -d '{
    "sql": "INSERT INTO Customers (Name, City) VALUES (?, ?)",
    "params": ["Alice", "Winnipeg"]
  }'
```

### Update a record

```bash
curl -X POST http://127.0.0.1:8000/execute \
  -H "Authorization: Bearer change-this-to-a-long-random-secret" \
  -H "Content-Type: application/json" \
  -d '{
    "sql": "UPDATE Customers SET City = ? WHERE ID = ?",
    "params": ["Toronto", 12]
  }'
```

### Delete a record

```bash
curl -X POST http://127.0.0.1:8000/execute \
  -H "Authorization: Bearer change-this-to-a-long-random-secret" \
  -H "Content-Type: application/json" \
  -d '{
    "sql": "DELETE FROM Customers WHERE ID = ?",
    "params": [12]
  }'
```

## Using Python as a client

Install the client package:

```bash
pip install requests
```

Example:

```python
import requests

BASE_URL = "http://127.0.0.1:8000"
TOKEN = "change-this-to-a-long-random-secret"

headers = {
    "Authorization": f"Bearer {TOKEN}"
}

response = requests.post(
    f"{BASE_URL}/query",
    headers=headers,
    json={
        "sql": "SELECT * FROM Customers WHERE ID = ?",
        "params": [12]
    },
    timeout=30
)

response.raise_for_status()
print(response.json())
```

## SQL parameters

Use `?` placeholders and pass values through the `params` array:

```json
{
  "sql": "SELECT * FROM Customers WHERE City = ?",
  "params": ["Winnipeg"]
}
```

Parameterized queries help prevent SQL injection through values. Do not concatenate untrusted input into SQL strings. Table names and column names generally cannot be passed as SQL parameters; validate them if they come from user input.

## Security

- Change the sample token to a long, random secret.
- Keep the token private. Anyone who has it can use the API.
- Do not commit real tokens or database files containing sensitive data.
- Prefer binding to `127.0.0.1` unless network access is needed.
- If network access is enabled, restrict access with a firewall and use HTTPS through a properly configured reverse proxy for connections over untrusted networks.
- Consider restricting allowed SQL operations if clients should not have unrestricted database access.
- Back up your MDB/ACCDB file before running write or delete operations.

## Troubleshooting

### `pyodbc` cannot find the Access driver

Install the Microsoft Access Database Engine / Access ODBC driver. Check that the driver architecture matches Python (32-bit vs. 64-bit).

### Database file cannot be opened

Check that `DB_FILE` points to the correct file and that the account running the API has permission to access it. The database may also be locked or opened exclusively by another process.

### `401 Unauthorized`

Check that the client's Bearer token exactly matches `SERVER_TOKEN` in the server script.

### SQL errors

Access SQL differs from SQL used by some other database engines. Verify table/column names, data types, and Access SQL syntax.

## License

Choose and add a license file (for example, MIT) if you intend to make this repository open source.
