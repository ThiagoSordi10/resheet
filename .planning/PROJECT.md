# resheet

## What This Is

Uma spreadsheet engine construída para aprendizado, com foco no motor de cálculo baseado em grafo de dependências. Exposta via REPL no terminal com sintaxe de fórmulas compatível com Excel/Sheets (=SUM, =IF, etc.). Futuramente, um agente de IA pode operar sobre as células como um usuário — lendo, escrevendo e transformando dados.

## Core Value

O grafo de dependências funciona corretamente: quando uma célula muda, exatamente as células dependentes são recalculadas, na ordem certa, sem ciclos, sem recálculos desnecessários.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Motor de cálculo com grafo de dependências (DAG) — detecta dependências entre células, recalcula em ordem topológica
- [ ] Parser de fórmulas com sintaxe Excel-compatível (=SUM, =IF, referências como A1, A1:B3, etc.)
- [ ] Avaliação de fórmulas com funções básicas (SUM, IF, AVG, MIN, MAX, referências diretas)
- [ ] Detecção de referências circulares com erro descritivo
- [ ] REPL no terminal — inserir valores/fórmulas, ver resultados, navegar células
- [ ] Persistência básica — salvar/carregar estado da planilha

### Out of Scope

- Interface web ou GUI visual — foco é o motor e o terminal; web é exploração futura
- Compatibilidade total com todos os formatos Excel (.xlsx) — não é objetivo de aprendizado
- Camada agêntica — mencionada como interesse futuro, mas fora do escopo v1; requer engine estável primeiro
- Colaboração em tempo real — complexidade desnecessária para o objetivo de aprendizado

## Context

- Projeto de aprendizado/exploração pessoal — sem restrições de prazo ou usuários externos
- Linguagem ainda não definida — decisão a ser tomada na fase de pesquisa (candidatos: Rust, Python, Go, TypeScript)
- O problema central — grafo de dependências com avaliação topológica — é um problema clássico de compiladores/runtimes, vale estudar como Excel e outros o resolvem
- A parte agêntica (IA operando nas células) foi mencionada como interesse genuíno mas reconhecidamente secundária ao motor

## Constraints

- **Aprendizado**: Construir do zero onde possível — o objetivo é entender, não apenas fazer funcionar
- **Terminal first**: UI via REPL; sem dependências de browser/framework UI no escopo v1
- **Linguagem**: A ser decidida — deve favorecer clareza na implementação do DAG e performance razoável

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Sintaxe Excel-compatível | Familiar, benchmarks claros, facilita testar contra comportamento conhecido | — Pending |
| REPL no terminal como UI v1 | Remove complexidade de UI; permite focar no motor | — Pending |
| Camada agêntica fora do v1 | Engine instável + agente = bugs difíceis de diagnosticar; engine primeiro | — Pending |

## Evolution

Este documento evolui a cada transição de fase e milestone.

**Após cada transição de fase** (via `/gsd-transition`):
1. Requisitos invalidados? → Mover para Out of Scope com motivo
2. Requisitos validados? → Mover para Validated com referência à fase
3. Novos requisitos emergiram? → Adicionar em Active
4. Decisões a registrar? → Adicionar em Key Decisions
5. "What This Is" ainda preciso? → Atualizar se divergiu

**Após cada milestone** (via `/gsd-complete-milestone`):
1. Revisão completa de todas as seções
2. Core Value check — ainda a prioridade certa?
3. Auditar Out of Scope — motivos ainda válidos?
4. Atualizar Context com estado atual

---
*Last updated: 2026-04-13 after initialization*
