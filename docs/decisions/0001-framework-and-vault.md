# 0001 — Separate the framework and vault

## Decision

Keep the framework in `okf-wiki-skills` and create a separate private vault
called Real Second Brain.

## Context

The existing PARA vault will not be migrated in bulk. The new vault allows the
method to be validated without changing the previous collection. The framework
must be publishable without exposing private content.

## Consequences

Skills carry invariants and extension points. Each method instance keeps its
specific decisions under `wiki/governance/`.
