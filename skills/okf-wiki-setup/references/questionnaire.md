# Setup questionnaire

Ask exactly these five initialization questions:

1. Vault name (non-empty text).
2. Content language (BCP 47 tag; default `en`).
3. Default sensitivity (`public`, `private`, or `confidential`; default `private`).
4. Authorized AI providers (zero or more names).
5. Whether to retain the full taxonomy or a subset that includes `Source`, `Concept`, `Governance`, and `Attested Computation`.

Git consent and write approval are separate safety confirmations, not questionnaire questions.
