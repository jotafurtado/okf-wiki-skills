# 0001 — Separar framework e vault

## Decisão

Manter o framework em `okf-wiki-skills` e criar um vault privado separado,
chamado Real Second Brain.

## Contexto

O vault PARA existente não será migrado em massa. O novo vault permite validar
o método sem alterar o acervo anterior. O framework precisa ser publicável sem
expor conteúdo privado.

## Consequências

As skills carregam invariantes e pontos de extensão. A instância do método
mantém decisões específicas em `wiki/governance/`.
