"""
connection.py
--------------
Gerencia a conexão com o SQLite de um jeito seguro para uso simultâneo:
- App desktop (patrão) + servidor web (funcionários no celular) acessam o
  MESMO arquivo database.db ao mesmo tempo.
- PRAGMA journal_mode=WAL permite vários leitores ao mesmo tempo que um
  escritor, sem travar a leitura.
- Um lock global (write_lock) serializa as ESCRITAS, evitando o erro
  "database is locked" quando dois usuários salvam no mesmo instante.

Isso é suficiente para o porte de um açougue/espetaria (poucos usuários
simultâneos). Se o negócio crescer muito (várias unidades, dezenas de
usuários), o caminho natural é migrar para PostgreSQL/MySQL mantendo a
mesma interface (get_connection / write_lock) usada pelos controllers.
"""

import sqlite3
import threading
from pathlib import Path

from database.schema import SCHEMA_SQL, seed_data

DB_PATH = Path(__file__).resolve().parent / "database.db"

_local = threading.local()
_write_lock = threading.Lock()


def _new_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=15000;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def get_connection() -> sqlite3.Connection:
    """Retorna uma conexão própria da thread atual (Flask cria uma thread por
    requisição; o app desktop roda na sua própria thread principal)."""
    if not hasattr(_local, "conn"):
        _local.conn = _new_connection()
    return _local.conn


class write_lock:
    """Context manager para operações de escrita.

    Uso:
        with write_lock() as conn:
            conn.execute("INSERT INTO ...", (...))
    Faz commit automático se não houver exceção, e rollback caso contrário.
    O lock garante que duas escritas (ex: dois funcionários salvando produção
    ao mesmo tempo) nunca colidam.
    """

    def __enter__(self) -> sqlite3.Connection:
        _write_lock.acquire()
        return get_connection()

    def __exit__(self, exc_type, exc, tb):
        conn = get_connection()
        try:
            if exc_type is None:
                conn.commit()
            else:
                conn.rollback()
        finally:
            _write_lock.release()
        return False  # não suprime exceções


def init_db():
    """Cria as tabelas (se não existirem) e popula dados iniciais."""
    conn = get_connection()
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    seed_data(conn)