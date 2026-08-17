# Deferred findings

| Finding | Status | Resolution |
|---|---|---|
| Duplicate source capture | Resolved | `capture_source.py` records stable SHA-256 identity and canonical URL provenance, then rejects repeated bytes without writing another source. |
| Repeat ingestion | Resolved | `ingest_source.py` records source processing state and requires an explicit, state-confined `--update` path that preserves Human Notes and prevents concept fragmentation. |
