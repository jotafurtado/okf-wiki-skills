# 0002 — Conhecimento compilado a partir de fontes imutáveis

## Decisão

Usar `sources/`, `wiki/` e `outputs/`. A wiki é gerenciada pelo agente e fontes
são imutáveis após a captura.

## Consequências

- Correções entram como nova fonte, errata ou conversão revisada.
- Uma página da wiki preserva somente a seção `# Human Notes`.
- Conclusões de sessões de IA são fontes `ai-assisted` e não evidência primária.
- E-mails e outros direcionamentos ficam em `outputs/` até o usuário decidir
  preservar uma decisão ou conhecimento durável.
