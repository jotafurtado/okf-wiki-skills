# Source metadata

`scripts/capture_source.py` maintains `sources/manifest.json`. Each entry has
this shape:

```yaml
id: sha256:<full-content-hash>
sha256: <full-content-hash>
canonical_url: https://example.com/page # null for non-web sources
origin: external | human | ai-assisted
source_kind: original | capture | transcript | knowledge-note | erratum
sensitivity: public | private | confidential
confidence: high | medium | low
created: YYYY-MM-DD
original_path: sources/originals/<stable-name>
capture_path: sources/captures/<stable-name>.md # null without conversion
conversion:                                  # null without conversion
  tool: markitdown
  version: 0.1.6
  command: python -m markitdown <original_path> -o <capture_path>
  verification: reviewed | partial | failed
```

The content hash is the stable source identity. Canonical URLs are normalized
to lowercase scheme and host, default ports and fragments removed. A source
whose hash is already in the manifest is a duplicate: report its existing path
and perform no file writes. Changed bytes are a new immutable source even when
the canonical URL is unchanged.

`knowledge-note` means a human-authored or AI-assisted conclusion that may
guide research but is not primary evidence. Preserve references and open
questions within it. Use `verification: partial` whenever conversion coverage,
tables, images, OCR or attachments could not be confirmed.
