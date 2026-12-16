import os, uuid
import pymysql

def uid(): return str(uuid.uuid4())

def conn():
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", "3308")),
        user=os.environ.get("DB_USER", "hanpan"),
        password=os.environ.get("DB_PASSWORD", "hanpan-pass"),
        database=os.environ.get("DB_NAME", "hanpan_shop"),
        cursorclass=pymysql.cursors.DictCursor, autocommit=True)

def all_rows(sql, params=()):
    with conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, params); return cur.fetchall()

def one(sql, params=()):
    rows = all_rows(sql, params)
    return rows[0] if rows else None

def execute(sql, params=()):
    with conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, params); return cur.rowcount
