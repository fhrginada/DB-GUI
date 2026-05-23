import mysql.connector
from mysql.connector import Error

# ── Configuration ─────────────────────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "1234",
    "database": "Project",
    "autocommit": False,
}
_conn = None


def get_connection():
    """Return a live MySQL connection, reconnecting if needed."""
    global _conn
    try:
        if _conn is not None and _conn.is_connected():
            return _conn
        _conn = mysql.connector.connect(**DB_CONFIG)
        return _conn
    except Error as e:
        raise ConnectionError(f"Database connection failed: {e}")


def execute_query(query, params=None, fetch=False):
    """
    Run any SQL query safely.

    Parameters
    ----------
    query  : str   – SQL with %s placeholders
    params : tuple – values for placeholders (optional)
    fetch  : bool  – True → return list of dicts; False → return lastrowid

    Returns
    -------
    list[dict] if fetch=True, else int (lastrowid)
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        if fetch:
            result = cursor.fetchall()
            return result
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        conn.rollback()
        raise RuntimeError(f"Query failed:\n{query}\n\nError: {e}")
    finally:
        cursor.close()


def execute_many(query, data):
    """Insert/update multiple rows at once. data = list of tuples."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.executemany(query, data)
        conn.commit()
    except Error as e:
        conn.rollback()
        raise RuntimeError(f"Batch query failed: {e}")
    finally:
        cursor.close()


def close_connection():
    """Call this when the app exits."""
    global _conn
    if _conn and _conn.is_connected():
        _conn.close()
        _conn = None