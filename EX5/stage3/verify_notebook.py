"""Verify the inline notebook without importing the matching repository sources."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "Inventory_Agent_Stage_3.ipynb"
CHECKPOINT_SQL = ROOT / "supabase" / "migrations" / "20261129201341_inventory_stage1_checkpoints.sql"


def load_inline():
    assert importlib.util.find_spec("stage3") is None, "Test must not locate project modules"
    document = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    assert document["nbformat"] == 4 and document["metadata"]["colab"] == {"provenance": []}
    namespace = {"__name__": "inline_notebook"}
    definitions = True
    for index, cell in enumerate(document["cells"]):
        source = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            if source == "## Initialize and preflight":
                definitions = False
            continue
        assert cell["execution_count"] is None and cell["outputs"] == []
        assert not re.search(r"(?m)^\s*(?:from|import) stage3\b", source)
        source = "".join(line for line in source.splitlines(keepends=True) if not line.startswith("%pip"))
        compiled = compile(source, f"notebook cell {index}", "exec")
        if definitions:
            exec(compiled, namespace)
    return SimpleNamespace(**namespace)


class FakeSupabase:
    def __init__(self, run):
        self.run = run
        self.writes = []
        self.orders = []
        self.uncertain = False

    def rpc(self, name, params):
        def execute():
            assert params["p_run"] == self.run
            if name == "inventory_snapshot":
                payload = {
                    "state": {"scenario": "disruption", "clock": "2026-03-01", "deadline": "2026-03-15",
                              "currency": "USD", "budget": "20000"},
                    "products": [], "reserved": "0", "order_activity": [], "orders": list(self.orders),
                }
            elif name == "inventory_draft":
                self.writes.append(name)
                payload = {"id": "00000000-0000-4000-8000-000000000123", "supplier": params["p_supplier"],
                           "request_key": params["p_key"], "lines": params["p_lines"], "total": 560,
                           "merchandise": 560, "fee": 0, "shipping": 0, "sent_on": None}
                self.orders.append(payload)
                if self.uncertain:
                    raise TimeoutError
            elif name == "inventory_send":
                self.writes.append(name)
                payload = {**self.orders[0], "sent_on": "2026-03-01", "due_on": "2026-03-04"}
                self.orders[0] = payload
            else:
                raise AssertionError(name)
            return SimpleNamespace(data=payload)

        return SimpleNamespace(execute=execute)


class ScriptedModel:
    def __init__(self, callbacks, expected_names):
        self.callbacks = iter(callbacks)
        self.expected_names = set(expected_names)

    def bind_tools(self, tools, **options):
        assert {tool.name for tool in tools} == self.expected_names
        return self

    def invoke(self, messages):
        return next(self.callbacks)(messages)


def test_graph(nb, saver):
    run = "00000000-0000-4000-8000-000000000001"
    client = FakeSupabase(run)
    thread = nb.make_thread_id(run)
    service = nb.InventoryService(lambda name, params: client.rpc(name, params).execute().data, run)
    draft = {"supplier": "west", "request_key": "disruption:west",
             "lines": [{"sku": "paper", "quantity": 100}]}

    def tool(name, args, identifier, expected=None):
        def respond(messages):
            if expected is not None:
                assert expected in messages[-1].content, messages[-1].content
            return nb.AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": identifier}])
        return respond

    def respond(messages):
        return nb.AIMessage(content="Scripted result visible.")

    def run_script(callbacks, write=False):
        graph = nb.build_inventory_graph(ScriptedModel(callbacks, nb.MODEL_METHODS), service, saver)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            nb.run_turn(graph, thread, "Scripted prompt", allow_orders=write)
        return graph, output.getvalue()

    _, trace = run_script([
        tool("create_purchase_order", draft, "analysis"),
        tool("list_inventory", {}, "analysis-read", "analysis-only"), respond,
    ])
    assert "Tool call [analysis]" in trace and "Tool result [analysis]" in trace
    assert "Agent: Scripted result visible." in trace and not client.writes

    _, trace = run_script([
        tool("create_purchase_order", draft, "unread"),
        tool("list_inventory", {}, "inventory", "Read existing orders"),
        tool("create_purchase_order", {**draft, "request_key": "split-2"}, "wrong-key"),
        tool("list_inventory", {}, "refresh", "stable draft key"),
        tool("create_purchase_order", draft, "draft"),
        tool("list_inventory", {}, "existing"),
        tool("send_purchase_order", {"order_id": "00000000-0000-4000-8000-000000000123"}, "send"),
        respond,
    ], write=True)
    assert client.writes == ["inventory_draft", "inventory_send"]
    assert "Tool result [send] send_purchase_order (success)" in trace
    assert client.orders[0]["due_on"] == "2026-03-04"

    client.uncertain = True
    graph, trace = run_script([
        tool("list_inventory", {}, "reconcile-read"),
        tool("create_purchase_order", draft, "uncertain"),
        tool("create_purchase_order", draft, "blind-retry", "Write outcome unconfirmed"),
        respond,
    ], write=True)
    assert client.writes == ["inventory_draft", "inventory_send", "inventory_draft"]
    assert "Read existing orders" in trace
    assert graph.get_state(nb.graph_config(thread)).values["messages"]
    assert nb.graph_config(thread)["recursion_limit"] == 30

    check = ScriptedModel([tool("check_inventory_access", {}, "probe")], ["check_inventory_access"])
    nb.validate_model(check)
    bad = ScriptedModel([respond], ["check_inventory_access"])
    try:
        nb.validate_model(bad)
    except RuntimeError as exc:
        assert "preflight failed" in str(exc)
    else:
        raise AssertionError("Preflight accepted a model response without a tool call")
    import httpx
    from openai import APIStatusError

    for status, code, expected in (
        (401, "invalid_api_key", "rejected authentication"),
        (429, "insufficient_quota", "quota exhausted"),
        (429, "rate_limit_exceeded", "rate limit reached"),
    ):
        def reject(_):
            response = httpx.Response(status, request=httpx.Request("POST", "https://example.invalid"))
            raise APIStatusError("sensitive provider text", response=response, body={"code": code})

        try:
            nb.validate_model(ScriptedModel([reject], ["check_inventory_access"]))
        except RuntimeError as exc:
            assert expected in str(exc) and "sensitive provider text" not in str(exc)
        else:
            raise AssertionError("Preflight accepted a rejected API request")
    print("Inline graph passed: 14 tools, visible trace, stable key, order gating, uncertain write, safe preflight diagnostics")


def test_supabase_preflight(nb):
    import httpx

    run = "00000000-0000-4000-8000-000000000001"
    snapshot = FakeSupabase(run).rpc("inventory_snapshot", {"p_run": run}).execute().data

    def check_response(status, payload=None, expected=None):
        def respond(request):
            assert request.url.path == "/rest/v1/rpc/inventory_snapshot"
            assert json.loads(request.content) == {"p_run": run}
            if payload is None:
                return httpx.Response(status, content="not JSON")
            return httpx.Response(status, json=payload)

        client = nb.create_inventory_client("https://example.invalid", "sb_secret_test_placeholder")
        api = client.postgrest
        with api.session as original, httpx.Client(
            headers=original.headers, transport=httpx.MockTransport(respond)
        ) as mock_http:
            api.session = mock_http
            try:
                nb.verify_inventory_rpc(client, run)
            except RuntimeError as exc:
                assert expected and expected in str(exc) and "private response" not in str(exc)
            else:
                assert expected is None

    for key, expects_bearer in (("sb_secret_test_placeholder", False), ("legacy-test-placeholder", True)):
        client = nb.create_inventory_client("https://example.invalid", key)
        with client.postgrest.session as http:
            request = http.build_request("POST", "/rpc/inventory_snapshot")
            assert request.headers["apikey"] == key
            assert ("authorization" in request.headers) == expects_bearer
    check_response(200, snapshot)
    check_response(200, expected="could not decode")
    check_response(401, {"message": "private response"}, "HTTP 401")
    check_response(404, {"code": "PGRST202", "message": "private response"}, "schema cache")
    check_response(403, {"code": "42501", "message": "private response"}, "SUPABASE_KEY")
    print("Supabase preflight passed: successful snapshot and safe role/schema diagnostics")


def test_database(nb):
    dsn = os.environ.get("TEST_DATABASE_URL")
    if not dsn:
        print("PostgreSQL reconnection skipped: no explicit TEST_DATABASE_URL")
        return
    psycopg = nb.psycopg
    run = "00000000-0000-4000-8000-000000000002"
    thread = nb.make_thread_id(run)
    client = FakeSupabase(run)
    service = nb.InventoryService(lambda name, params: client.rpc(name, params).execute().data, run)

    def connect():
        try:
            return psycopg.connect(dsn, connect_timeout=5, autocommit=True,
                                   row_factory=nb.dict_row, prepare_threshold=0)
        except psycopg.Error:
            raise RuntimeError("Could not connect to TEST_DATABASE_URL") from None

    with connect() as connection:
        populated = connection.execute("""
            select exists(select from pg_namespace
              where nspname not in ('public','information_schema') and nspname not like 'pg_%')
              or exists(select from pg_class where relnamespace='public'::regnamespace)
              or exists(select from pg_proc where pronamespace='public'::regnamespace)
              or exists(select from pg_extension where extname <> 'plpgsql') as populated
        """).fetchone()
        if populated["populated"]:
            raise RuntimeError("Use a fresh empty disposable TEST_DATABASE_URL")
        with connection.transaction():
            connection.execute("""
                do $$
                begin
                  if not exists(select from pg_roles where rolname='anon') then create role anon nologin; end if;
                  if not exists(select from pg_roles where rolname='authenticated') then create role authenticated nologin; end if;
                  if not exists(select from pg_roles where rolname='service_role') then create role service_role nologin bypassrls; end if;
                end $$;
            """)
            connection.execute(CHECKPOINT_SQL.read_text(encoding="utf-8"), prepare=False)
        saver = nb.prepare_checkpointer(connection)
        model = ScriptedModel([lambda _: nb.AIMessage(content="Saved first answer.")], nb.MODEL_METHODS)
        graph = nb.build_inventory_graph(model, service, saver)
        graph.invoke({"messages": [nb.HumanMessage(content="Original question.")]}, nb.graph_config(thread))
        backend = connection.info.backend_pid
    assert connection.closed

    with connect() as new_connection:
        assert new_connection.info.backend_pid != backend

        def followup(messages):
            assert [message.content for message in messages[1:]] == [
                "Original question.", "Saved first answer.", "Follow-up question.",
            ]
            return nb.AIMessage(content="Restored answer.")

        saver = nb.prepare_checkpointer(new_connection)
        graph = nb.build_inventory_graph(ScriptedModel([followup], nb.MODEL_METHODS), service, saver)
        assert graph.get_state(nb.graph_config(thread)).values["messages"][-1].content == "Saved first answer."
        assert not graph.get_state(nb.graph_config(nb.make_thread_id(run))).values
        result = graph.invoke({"messages": [nb.HumanMessage(content="Follow-up question.")]}, nb.graph_config(thread))
        assert result["messages"][-1].content == "Restored answer."
        with new_connection.transaction(force_rollback=True):
            new_connection.execute("delete from inventory_checkpoints.checkpoint_migrations where v=9")
            try:
                nb.prepare_checkpointer(new_connection)
            except RuntimeError as exc:
                assert "does not match" in str(exc)
            else:
                raise AssertionError("Accepted a checkpoint version mismatch")
    print("PostgreSQL checkpoint passed: fresh connection restored a thread, isolated a new thread, rejected version drift")


if __name__ == "__main__":
    if sys.argv[1:] == ["--isolated"]:
        from langgraph.checkpoint.memory import InMemorySaver

        notebook = load_inline()
        test_graph(notebook, InMemorySaver())
        test_supabase_preflight(notebook)
        test_database(notebook)
    else:
        with TemporaryDirectory(prefix="inventory-stage3-inline-") as workdir:
            subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--isolated"],
                           cwd=workdir, check=True)
