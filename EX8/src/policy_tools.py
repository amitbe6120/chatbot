"""Stage 3 retrieval against the existing index."""
import http.client
import json
import math
import re

from .config import KEY, reader, secret

SOURCE = "Ferncastle_Home_Policy.pdf"
MODEL = "text-embedding-3-small"
TOP_K = 5
DOCUMENT_HASH = "ed298abcf318e38051a2e629487e11abcf105ba11d4257d2b76d1473d3e194ae"


def embed(texts):
    if not texts:
        return []
    token = secret(KEY)
    try:
        client = http.client.HTTPSConnection("api.openai.com", timeout=35)
        try:
            client.request("POST", "/v1/embeddings",
                           body=json.dumps({"model": MODEL, "input": texts, "encoding_format": "float"}),
                           headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
            response = client.getresponse()
            if response.status != 200:
                raise RuntimeError()
            payload = json.load(response)
        finally:
            client.close()
        items = sorted(payload["data"], key=lambda item: item["index"])
        vectors = [item["embedding"] for item in items]
        if ([item["index"] for item in items] != list(range(len(texts)))
                or any(len(v) != 1536 or not all(map(math.isfinite, v)) or not any(v) for v in vectors)):
            raise ValueError()
        return [json.dumps(v, allow_nan=False) for v in vectors]
    except Exception:
        raise RuntimeError("Embedding request failed. Check API access, quota and network.") from None


def vector_path(db):
    from psycopg import sql
    schema = db.execute("""
        SELECT n.nspname AS name FROM pg_extension e
        JOIN pg_namespace n ON e.extnamespace = n.oid WHERE e.extname = 'vector'
    """).fetchone()["name"]
    db.execute(sql.SQL("SET LOCAL search_path TO pg_catalog, {}").format(sql.Identifier(schema)))


FIELDS = """chunk_id, source, document_sha256, model, section_id, title,
            parent_id, parent_title, page_start, page_end, part, content"""
VERSION = (SOURCE, DOCUMENT_HASH, MODEL)
FILTER = "source = %s AND document_sha256 = %s AND model = %s"


def get_policy_section(section_id: str):
    """Look up a numbered section and its children."""
    if not isinstance(section_id, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", section_id):
        raise ValueError("Expected a section identifier.")
    identifier = section_id
    with reader() as db:
        return db.execute(f"""
            SELECT {FIELDS} FROM ferncastle_rag.policy_chunks
            WHERE {FILTER} AND (section_id = %s OR parent_id = %s)
            ORDER BY string_to_array(section_id, '.')::int[], part
        """, (*VERSION, identifier, identifier)).fetchall()


def search_policy(query: str):
    """Find the five nearest passages for a policy question."""
    question, top_k = query, TOP_K
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Supply a policy question.")
    vector = embed([question])[0]
    with reader() as db:
        vector_path(db)
        return db.execute(f"""
            SELECT {FIELDS}, 1 - (embedding <=> %s::vector) AS similarity
            FROM ferncastle_rag.policy_chunks WHERE {FILTER}
            ORDER BY similarity DESC, chunk_id LIMIT %s
        """, (vector, *VERSION, top_k)).fetchall()
