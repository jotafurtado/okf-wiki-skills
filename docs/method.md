# Método OKF Wiki

## Propósito

Transformar fontes pessoais e profissionais em uma wiki Markdown navegável no
Obsidian, mantida por agentes e auditável por humanos. O método usa o workflow
de LLM Wiki e torna `wiki/` um bundle OKF.

## Limites de responsabilidade

O framework define invariantes e pontos de extensão. Cada vault define sua
taxonomia concreta, profiles, sensibilidade, provedores autorizados e política
de links em `wiki/governance/`.

O framework nunca permite que a configuração local enfraqueça estes
invariantes:

1. `sources/` é imutável depois da captura.
2. Todo conceito não reservado em `wiki/` possui frontmatter YAML válido e
   `type` não vazio.
3. Todo `type` usado pertence à taxonomia local vigente.
4. Mudanças de taxonomia são registradas e versionáveis.
5. Relações internas usam links Markdown normais, não duas sintaxes concorrentes.
6. O agente não resolve contradições silenciosamente.

## Ciclo de vida

### Captura

Coloque o material em `sources/` e registre sua procedência. O conteúdo pode
ser um original, uma página clipada, uma transcrição, uma conversão do
MarkItDown ou uma conclusão revisada de uma sessão com IA.

Uma conclusão de sessão é uma fonte `ai-assisted`, não uma fonte primária. Ela
deve conter contexto, referências, questões abertas e nível de confiança. A
transcrição integral da conversa é opcional e não é preservada por padrão.
Conversões com MarkItDown registram ferramenta, versão e comando e passam por
uma verificação de cobertura antes de serem consideradas completas.

### Ingestão

O agente lê a fonte e a governança local, apresenta os principais achados e
aguarda confirmação antes de escrever na wiki. Em seguida cria ou atualiza
páginas, relações, citações, índice e log.

### Consulta

O agente começa pelo índice e lê somente as páginas relevantes. Uma resposta
útil não se torna conhecimento persistente sem solicitação explícita.

### Lint

O lint combina a validação estrutural do OKF com regras locais: taxonomia,
profiles, links, proveniência, contradições, páginas órfãs e consistência do
índice. Durante o piloto ele roda após cada ingestão, mas só corrige conteúdo
mediante solicitação.

## Classificação

`type` descreve a forma de conhecimento e é pequeno, controlado e estável.
`profile` descreve a estrutura especializada. Tags e facetas descrevem o
assunto. Assim, `legal-contract` pode ser um profile de `Artifact`, sem criar
um novo tipo para cada domínio.

Taxonomia inicial:

`Source`, `Entity`, `Artifact`, `Concept`, `Claim`, `Rule`, `Decision`,
`Procedure`, `Event`, `Metric`, `Question` e `Governance`.

O agente pode criar um profile novo automaticamente. Pode criar um novo type
somente se não houver tipo adequado e se a categoria exigir ciclo de vida,
template e consultas próprios; a revisão deve atualizar a taxonomia e o log.

## Proveniência e relações

Fatos, números, regras e interpretações precisam citar a fonte e, quando
possível, o localizador preciso (página, seção, timestamp ou trecho). Notas
pessoais usam `origin: human`.

Relações significativas ficam em `# Relations`, com vocabulário controlado:
`supports`, `contradicts`, `supersedes`, `depends_on`, `part_of` e
`related_to`. Links por mera menção são evitados.

## Operação pessoal e publicação

O vault é privado, pode conter material confidencial e pode ser processado por
provedores de IA autorizados pelo usuário. O repositório do framework contém
apenas regras, templates, documentação e fixtures sintéticos. Git é obrigatório
para ambos; commits nunca são automáticos.
