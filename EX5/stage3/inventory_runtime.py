from datetime import date
from importlib.metadata import version
from urllib.parse import urlsplit

import psycopg
from httpx import HTTPError
from langgraph.checkpoint.postgres import PostgresSaver
from postgrest.exceptions import APIError as PostgrestAPIError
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


def verify_inventory_rpc(client, run_id):
    try:
        inventory_service(client, run_id).list_inventory()
    except PostgrestAPIError as exc:
        # The SDK uses an integer HTTP status when the gateway response does
        # not match the structured PostgREST error schema.
        code = str(exc.code)
        if code == "PGRST202":
            hint = "The Data API could not find inventory_snapshot. Check the selected project's RPC and schema cache."
        elif code == "22023":
            hint = "The Data API rejected the current run. Retry once if the demo was just reset."
        elif code in {"401", "403", "42501", "PGRST301", "PGRST302", "PGRST303"}:
            hint = "Check that SUPABASE_KEY is an active secret or legacy service_role key from the SUPABASE_URL project."
        elif code.isascii() and code.isdecimal() and len(code) == 3 and code.startswith("2"):
            hint = "The Data API responded successfully but the client could not decode its response."
        elif code == "404":
            hint = "The Data API endpoint or RPC was not found. Check the project URL and Data API configuration."
        else:
            hint = "Check the Supabase Data API logs for the inventory_snapshot request."
        safe_codes = {"42501", "22023", "PGRST202", "PGRST301", "PGRST302", "PGRST303"}
        if len(code) == 3 and code.isascii() and code.isdecimal() and 100 <= int(code) <= 599:
            detail = f" (HTTP {code})"
        else:
            detail = f" ({code})" if code in safe_codes else ""
        raise RuntimeError(f"Supabase inventory RPC preflight failed{detail}. {hint}") from None
    except HTTPError:
        raise RuntimeError("Could not reach the Supabase Data API. Check SUPABASE_URL and connectivity.") from None
    except RuntimeError:
        raise RuntimeError("Supabase inventory RPC did not return the stage 3 snapshot fields.") from None
    except Exception:
        raise RuntimeError("Could not read the inventory snapshot returned by the Supabase Data API.") from None


def create_inventory_client(url, key):
    client = create_client(url, key, options=ClientOptions(postgrest_client_timeout=20))
    if key.startswith("sb_secret_"):
        # This SDK also puts the key in Authorization. Secret keys are opaque
        # API keys, so send them to the Data API only in the apikey header.
        client.postgrest.session.headers.pop("Authorization", None)
    return client


def decode_inventory_rpc(client, name, params):
    # Use Supabase's authenticated PostgREST HTTP session and decode the JSON
    # body directly, avoiding the SDK's SingleAPIResponse validation layer.
    api = client.postgrest
    response = api.session.post(str(api.base_url.joinpath("rpc", name)), json=params)
    try:
        payload = response.json()
    except ValueError:
        raise PostgrestAPIError({"code": response.status_code}) from None
    if not response.is_success:
        code = payload.get("code") if isinstance(payload, dict) else None
        message = payload.get("message") if isinstance(payload, dict) else None
        raise PostgrestAPIError({"code": code or response.status_code, "message": message})
    return payload


def inventory_service(client, run_id):
    return InventoryService(lambda name, params: decode_inventory_rpc(client, name, params), run_id)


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
        key = colab_secret("SUPABASE_KEY").strip()
        if key.startswith("sb_publishable_"):
            raise RuntimeError("SUPABASE_KEY is a publishable key. Set it to the project's secret or legacy service_role key.")
        uri = colab_secret("SUPABASE_DB_URI")
        sslmode = session_pooler_settings(url, uri)
        try:
            connection = psycopg.connect(
                uri, sslmode=sslmode, connect_timeout=10, row_factory=dict_row,
                autocommit=True, prepare_threshold=0,
            )
        except psycopg.Error:
            raise RuntimeError("Could not connect to the configured Supabase session pooler") from None
        try:
            connection.execute("set statement_timeout = '30s'")
            try:
                client = create_inventory_client(url, key)
            except Exception:
                raise RuntimeError("Could not initialize the Supabase client. Check SUPABASE_URL and SUPABASE_KEY.") from None
            session = cls(client, None, connection)
            current = connection.execute("select run_id from inventory.demo_state").fetchone()
            if current is None:
                raise RuntimeError("The PostgreSQL connection opened, but inventory.demo_state has no current run.")
            verify_inventory_rpc(client, current["run_id"])
            session.model = configured_model(colab_secret("OPENAI_API_KEY"), colab_secret("OPENAI_MODEL"))
            return session
        except psycopg.Error:
            connection.close()
            raise RuntimeError("The PostgreSQL connection opened, but querying inventory.demo_state or setting its timeout failed.") from None
        except RuntimeError:
            connection.close()
            raise

    def service(self, thread_id):
        return inventory_service(self.client, thread_run_id(thread_id))

    def graph(self, thread_id):
        return build_inventory_graph(self.model, self.service(thread_id), self.checkpointer)

    def reset_scenario(self, scenario, message_seed=None):
        if message_seed is None:
            return self._operator("select inventory.reset_demo(%s) as value", (scenario,))
        if type(message_seed) is not int or not 0 <= message_seed <= 2147483647:
            raise ValueError("Use a whole-number message seed between 0 and 2147483647")
        return self._operator("select inventory.reset_demo(%s,%s) as value", (scenario, message_seed))

    def advance_clock(self, thread_id, target_date):
        if type(target_date) is not date:
            raise ValueError("Supply a target date")
        return self._operator(
            "select inventory.advance_clock(%s,%s) as value", (thread_run_id(thread_id), target_date)
        )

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
