from importlib.metadata import version
from urllib.parse import urlsplit

import psycopg
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row
from supabase import ClientOptions, create_client

# BEGIN LOCAL IMPORTS
from stage3.inventory_graph import build_inventory_graph, configured_model, thread_run_id
from stage3.inventory_tools import InventoryService
# END LOCAL IMPORTS

CHECKPOINT_PACKAGE = "3.2.1"
CHECKPOINT_VERSIONS = tuple(range(10))


def colab_secret(name):
    try:
        from google.colab import userdata
        value = userdata.get(name)
    except Exception:
        raise RuntimeError(f"Grant this notebook access to the Colab Secret {name}") from None
    if not value or not value.strip():
        raise RuntimeError(f"Set the Colab Secret {name}")
    return value


def session_pooler_settings(url, uri):
    """Require the selected project's SSL session pooler and sanitize URI errors."""
    try:
        params = conninfo_to_dict(uri)
        host = params.get("host", "")
        project_host = urlsplit(url).hostname or ""
        project = project_host.removesuffix(".supabase.co")
        if (
            not url.startswith("https://") or not project_host.endswith(".supabase.co")
            or not host.endswith(".pooler.supabase.com") or params.get("port") != "5432"
            or params.get("user") != f"postgres.{project}"
            or not params.get("password") or params.get("hostaddr")
            or params.get("sslmode", "require") not in {"require", "verify-ca", "verify-full"}
        ):
            raise ValueError
        return params.get("sslmode", "require")
    except (TypeError, ValueError, psycopg.Error):
        raise ValueError(
            "SUPABASE_DB_URI must be the matching Supabase session-pooler URI on port 5432 "
            "with SSL required and its password URL-encoded."
        ) from None


def prepare_checkpointer(connection):
    if version("langgraph-checkpoint-postgres") != CHECKPOINT_PACKAGE:
        raise RuntimeError("Install the pinned langgraph-checkpoint-postgres version")
    try:
        connection.execute("set search_path = inventory_checkpoints, pg_catalog")
        rows = connection.execute("select v from inventory_checkpoints.checkpoint_migrations order by v").fetchall()
    except psycopg.Error:
        raise RuntimeError("The pre-applied inventory_checkpoints migration is missing or inaccessible") from None
    if tuple(row["v"] for row in rows) != CHECKPOINT_VERSIONS:
        raise RuntimeError("The checkpoint schema does not match the pinned package migrations 0–9")
    return PostgresSaver(connection)


class InventoryGraphSession:
    """Keep the session-pooler connection open for graph access and notebook controls."""

    def __init__(self, client, model, connection):
        self.client = client
        self.model = model
        self.connection = connection
        self.checkpointer = prepare_checkpointer(connection)

    @classmethod
    def from_colab(cls):
        url = colab_secret("SUPABASE_URL")
        key = colab_secret("SUPABASE_KEY")
        uri = colab_secret("SUPABASE_DB_URI")
        sslmode = session_pooler_settings(url, uri)
        model = configured_model(colab_secret("OPENAI_API_KEY"), colab_secret("OPENAI_MODEL"))
        try:
            connection = psycopg.connect(
                uri, sslmode=sslmode, connect_timeout=10, row_factory=dict_row,
                autocommit=True, prepare_threshold=0,
            )
        except psycopg.Error:
            raise RuntimeError("Could not connect to the configured Supabase session pooler") from None
        try:
            connection.execute("set statement_timeout = '30s'")
            client = create_client(url, key, options=ClientOptions(postgrest_client_timeout=20))
            session = cls(client, model, connection)
            current = connection.execute("select run_id from inventory.demo_state").fetchone()
            InventoryService(client, current["run_id"]).list_inventory()
            return session
        except Exception:
            connection.close()
            raise RuntimeError("Could not verify the service-role RPC or pre-applied checkpoint migrations 0–9; check the project and stage 3 migration") from None

    def service(self, thread_id):
        return InventoryService(self.client, thread_run_id(thread_id))

    def graph(self, thread_id):
        return build_inventory_graph(self.model, self.service(thread_id), self.checkpointer)

    def reset_scenario(self, scenario):
        return self._operator("select inventory.reset_demo(%s) as value", (scenario,))

    def advance_clock(self, thread_id, days):
        if type(days) is not int or days <= 0:
            raise ValueError("Advance by a positive integer number of days")
        return self._operator("select inventory.advance_clock(%s,%s) as value", (thread_run_id(thread_id), days))

    def receive_due(self, thread_id):
        return self._operator("select inventory.receive_due(%s) as value", (thread_run_id(thread_id),))

    def _operator(self, statement, params):
        try:
            return self.connection.execute(statement, params).fetchone()["value"]
        except psycopg.Error:
            raise RuntimeError(
                "The operator command did not return a confirmed result. Check the current run and clock before retrying."
            ) from None

    def close(self):
        self.connection.close()
        self.client.postgrest.session.close()
