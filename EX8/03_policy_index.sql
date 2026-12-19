-- Run as the setup owner in one transaction. Keep an existing vector installation in place.
CREATE SCHEMA IF NOT EXISTS extensions;
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions;
CREATE SCHEMA IF NOT EXISTS ferncastle_rag;
REVOKE ALL ON SCHEMA ferncastle_rag FROM PUBLIC, ferncastle_reader;
GRANT USAGE ON SCHEMA ferncastle_rag TO ferncastle_reader;

DO $setup$
DECLARE
    location name;
BEGIN
    SELECT n.nspname INTO STRICT location
    FROM pg_extension e JOIN pg_namespace n ON n.oid = e.extnamespace
    WHERE e.extname = 'vector';
    EXECUTE format('GRANT USAGE ON SCHEMA %I TO ferncastle_reader', location);
    EXECUTE format('
        CREATE TABLE IF NOT EXISTS ferncastle_rag.policy_chunks (
            chunk_id text PRIMARY KEY,
            source text NOT NULL,
            document_sha256 text NOT NULL,
            section_id text NOT NULL,
            title text NOT NULL,
            parent_id text,
            parent_title text,
            page_start integer NOT NULL CHECK (page_start > 0),
            page_end integer NOT NULL CHECK (page_end >= page_start),
            part integer NOT NULL CHECK (part > 0),
            content text NOT NULL,
            content_sha256 text NOT NULL,
            model text NOT NULL,
            embedding %I.vector(1536) NOT NULL,
            UNIQUE (source, section_id, part)
        )', location);
END
$setup$;

ALTER TABLE ferncastle_rag.policy_chunks ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ferncastle_rag.policy_chunks FROM PUBLIC, anon, authenticated, ferncastle_reader;
GRANT SELECT ON ferncastle_rag.policy_chunks TO ferncastle_reader;
DROP POLICY IF EXISTS policy_reader ON ferncastle_rag.policy_chunks;
CREATE POLICY policy_reader ON ferncastle_rag.policy_chunks
    FOR SELECT TO ferncastle_reader USING (true);
