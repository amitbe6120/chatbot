"""Runtime configuration for support tools only."""
import os
from contextlib import contextmanager
from datetime import date

TODAY = date(2027, 2, 15)
KEY = "OPENAI_API_KEY"
READER = "SUPABASE_READER_DSN"


def secret(name):
    if name not in (KEY, READER):
        raise ValueError("Unsupported setting.")
    value = os.getenv(name)
    if not value:
        try:
            from google.colab import userdata
            value = userdata.get(name)
        except Exception:
            value = None
    if not value or not value.strip():
        raise RuntimeError(f"Missing {name}. Check notebook access or environment.")
    return value.strip()


@contextmanager
def reader():
    import psycopg
    from psycopg.rows import dict_row

    dsn = secret(READER)
    try:
        with psycopg.connect(dsn, sslmode="require", connect_timeout=15,
                             prepare_threshold=None, row_factory=dict_row) as db:
            db.read_only = True
            db.execute("SET LOCAL statement_timeout = '30s'")
            state = db.execute("""
                SELECT current_user AS role, current_setting('transaction_read_only') AS ro
            """).fetchone()
            if state != {"role": "ferncastle_reader", "ro": "on"} or not db.pgconn.ssl_in_use:
                raise RuntimeError()
            yield db
    except Exception:
        raise RuntimeError("Reader operation failed. Check TLS, role, read-only mode and grants.") from None
