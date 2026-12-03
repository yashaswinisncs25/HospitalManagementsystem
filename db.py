"""
Raw SQL database helper module using mysql-connector-python (NO ORM).
Provides connection pooling, parameterized query helpers, transaction support,
and beginner-friendly MySQL error translation.
"""

from contextlib import contextmanager
import mysql.connector
from mysql.connector import Error, pooling
from config import Config

_pool = None


def get_pool():
    """Lazily create and return a MySQL connection pool."""
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="hms_pool",
            pool_size=5,
            pool_reset_session=True,
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,
            autocommit=False,
        )
    return _pool


def get_connection():
    """Borrow a connection from the pool."""
    return get_pool().get_connection()


@contextmanager
def db_transaction():
    """
    Context manager for atomic multi-statement transactions.
    Commits on normal exit, rolls back on any exception.
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        yield conn, cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def query_all(sql, params=None):
    """Execute a SELECT query with parameters and return all rows as a list of dicts."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params or ())
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def query_one(sql, params=None):
    """Execute a SELECT query with parameters and return a single dict or None."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params or ())
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def execute_query(sql, params=None):
    """
    Execute an INSERT, UPDATE, or DELETE query with parameters.
    Returns the last inserted row ID (for INSERT) or affected row count.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params or ())
        conn.commit()
        return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def friendly_db_error(err):
    """
    Convert raw MySQL IntegrityError / DatabaseError into clear user-facing messages.
    Common MySQL error codes:
      1451: Cannot delete or update a parent row (foreign key constraint fails)
      1452: Cannot add or update a child row (foreign key constraint fails)
      1062: Duplicate entry for a UNIQUE key
      3819: CHECK constraint is violated
    """
    errno = getattr(err, "errno", None)
    if errno == 1451:
        return (
            "Cannot delete this record because other records (such as appointments, "
            "admissions, prescriptions, or bills) depend on it."
        )
    if errno == 1452:
        return "Invalid reference selected: the linked parent record does not exist."
    if errno == 1062:
        return "Duplicate value detected (phone, email, or unique name already exists)."
    if errno == 3819:
        return "Database check constraint violated. Please verify dates and numeric values."
    if isinstance(err, Error):
        return f"Database error: {err.msg}"
    return str(err)
