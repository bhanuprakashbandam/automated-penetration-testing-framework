import sqlite3
import os
import threading
from typing import Optional
from config import Config
from .schema import init_database


class DatabaseConnection:
    """
    Manages SQLite database connections with thread isolation and ensures schema initialization.
    Uses threading.local() so each worker thread and async request thread has its own connection,
    preventing SQLite cross-thread errors and lock contention.
    """

    def __init__(self, db_file: Optional[str] = None):
        self.db_file = db_file if db_file is not None else Config.DATABASE_FILE
        db_dir = os.path.dirname(self.db_file)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)

        self._local = threading.local()
        # Initialize database schema on the calling thread
        self._ensure_connection()

    def _ensure_connection(self) -> sqlite3.Connection:
        conn = getattr(self._local, "connection", None)
        if conn is None:
            conn = sqlite3.connect(self.db_file, timeout=30.0, check_same_thread=False)
            try:
                conn.execute("PRAGMA journal_mode = WAL;")
                conn.execute("PRAGMA busy_timeout = 5000;")
            except Exception:
                pass
            init_database(conn)
            self._local.connection = conn
        return conn

    @property
    def _connection(self) -> Optional[sqlite3.Connection]:
        """Backward-compatibility property accessing the current thread's connection."""
        return getattr(self._local, "connection", None)

    @_connection.setter
    def _connection(self, val: Optional[sqlite3.Connection]):
        self._local.connection = val

    def get_connection(self) -> sqlite3.Connection:
        """Return active SQLite connection for the current thread, opening one if necessary."""
        return self._ensure_connection()

    def cursor(self) -> sqlite3.Cursor:
        """Return a cursor on the active connection for the current thread."""
        return self._ensure_connection().cursor()

    def commit(self):
        """Commit pending changes on the current thread's connection."""
        conn = self._connection
        if conn:
            conn.commit()

    def rollback(self):
        """Rollback active transaction on the current thread's connection."""
        conn = self._connection
        if conn:
            conn.rollback()

    def close(self):
        """Safely close database connection for the current thread."""
        conn = self._connection
        if conn:
            try:
                conn.close()
            except Exception:
                pass
            finally:
                self._local.connection = None


__all__ = ["DatabaseConnection"]

