from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel
import pyodbc, secrets


# Authentication configuration
SERVER_TOKEN = "dont_keep_this_as_it_is_please"


def authenticate(authorization: str = Header(default=None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing token")

    scheme, _, client_token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not client_token:
        raise HTTPException(status_code=401, detail="Invalid auth format")

    if not secrets.compare_digest(client_token, SERVER_TOKEN):
        raise HTTPException(status_code=401, detail="Invalid token")

    return True
app = FastAPI()

# Your database here
DB_FILE = r"C:\database\mydb.mdb"

CONNECTION_STRING = (
    r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
    f"DBQ={DB_FILE};"
)


def get_connection():
    return pyodbc.connect(CONNECTION_STRING)


class Command(BaseModel):
    sql: str
    params: list = []


# Just to make you sure that connection is ok
@app.get("/health", dependencies=[Depends(authenticate)])
def health():
    try:
        conn = get_connection()
        conn.close()
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tables", dependencies=[Depends(authenticate)])
def tables():
    conn = get_connection()
    cursor = conn.cursor()

    result = [
        row.table_name
        for row in cursor.tables(tableType="TABLE")
    ]

    conn.close()
    return {"tables": result}


@app.post("/query", dependencies=[Depends(authenticate)])
def query(command: Command):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(command.sql, command.params)

        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()

        result = [
            dict(zip(columns, row))
            for row in rows
        ]

        return {"rows": result}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    finally:
        conn.close()

@app.post("/execute", dependencies=[Depends(authenticate)])
def execute(command: Command):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(command.sql, command.params)
        conn.commit()

        return {
            "success": True,
            "affected_rows": cursor.rowcount
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    finally:
        conn.close()