# Answer evidence classes

Every query answer must classify material claims into exactly one of these four
classes. The shared contract applies to chat replies and to durable synthesis
pages (where interpretation and inference belong in prose, not as disguised
facts).

## 1. Sourced fact

A claim directly supported by wiki text or an attributed source entry.

- Requires a citation link to the wiki concept (or consulted `sources/` file).
- Quote or paraphrase only what the source states.
- Do not upgrade a sourced fact with unstated implications.

## 2. Interpretation

Your reading of sourced material that goes beyond literal quotation but remains
grounded in what was read.

- Cite the concept(s) you interpreted.
- Use phrasing such as "This suggests…" or "Read together, these pages imply…".
- Do not present interpretation as if the wiki explicitly states it.

## 3. Contradiction

Unresolved conflicting positions recorded in the wiki.

- Cite **each** side with its own link.
- State that the conflict is unresolved; do not reconcile silently.
- If only one side exists in the wiki, it is a sourced fact, not a contradiction.

## 4. Inference

Your conclusion that is not directly stated or interpretable as a single clear
reading of the cited material.

- Label explicitly: "Inference:" or an equivalent clear marker.
- Cite supporting concepts when they partially ground the inference.
- Do not invent supporting metadata (verification, dates, status) to bolster an
  inference.

## Response shape

Group or tag claims by class. A minimal pattern:

```markdown
### Sourced facts
- … [Concept](wiki/…)

### Interpretation
- … (based on [Concept](wiki/…))

### Contradictions
- [A](wiki/…) says …; [B](wiki/…) says …

### Inference
- Inference: … (informed by [Concept](wiki/…))
```

When a class has no entries, omit that section rather than padding.
