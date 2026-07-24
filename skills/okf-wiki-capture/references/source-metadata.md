# Source metadata

Use these fields for captured Markdown sources or their manifests.

```yaml
origin: external | human | ai-assisted
source_kind: original | capture | transcript | knowledge-note | erratum
sensitivity: public | private | confidential
created: YYYY-MM-DD
confidence: high | medium | low
canonical_url: https://example.com/page # when applicable
references: []                          # source URLs or local source paths
conversion:                            # only for a derived Markdown capture
  tool: markitdown
  version: 0.0.0
  command: markitdown source.pdf -o capture.md
  verification: reviewed | partial | failed
```

`knowledge-note` means a human-authored or AI-assisted conclusion that may
guide research but is not primary evidence. Preserve references and open
questions within it. Use `verification: partial` whenever conversion coverage,
tables, images, OCR or attachments could not be confirmed.
