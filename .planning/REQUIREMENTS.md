# Requirements: resheet

**Defined:** 2026-04-13
**Core Value:** O grafo de dependências funciona corretamente — quando uma célula muda, exatamente as células dependentes são recalculadas, na ordem certa, sem ciclos, sem recálculos desnecessários.

## v1 Requirements

### Cell Model

- [ ] **CELL-01**: Engine representa células como endereços tipados (col, row) com suporte a notação A1 e conversão A1↔índice canônica
- [ ] **CELL-02**: Engine armazena valores escalares: número, string e booleano
- [ ] **CELL-03**: Engine distingue células de fórmula de células de valor literal
- [ ] **CELL-04**: Engine representa referências de célula como struct `{col, row, col_absolute, row_absolute}` — nunca como plain string

### Formula Parser

- [ ] **PARS-01**: Parser reconhece entrada com prefixo `=` como fórmula; outros valores como literais
- [ ] **PARS-02**: Lexer tokeniza números, strings, referências de célula (A1, $A$1, A$1, $A1), ranges (A1:B3), operadores e nomes de funções; diferencia `AA1` (ref) de `AA(` (função)
- [ ] **PARS-03**: Parser implementa precedência de operadores correta: `^` (associativo à direita) > unário > `*`/`/` > `+`/`-` > `&` > comparações
- [ ] **PARS-04**: Parser produz dois outputs simultâneos: AST e lista plana de dependências `[CellAddress]`
- [ ] **PARS-05**: Ranges permanecem como nó `RangeRef` no AST — nunca expandidos em tempo de parsing
- [ ] **PARS-06**: Parser aceita espaços em branco arbitrários entre tokens

### Dependency Graph (DAG)

- [ ] **DAG-01**: DAG mantém dual-map: `precedents[cell]` (o que esta célula lê) e `dependents[cell]` (quem depende desta célula)
- [ ] **DAG-02**: Ao sobrescrever uma fórmula, DAG remove arestas antigas antes de adicionar novas (sem arestas fantasma)
- [ ] **DAG-03**: DAG calcula ordem topológica via algoritmo de Kahn (BFS); células com in-degree > 0 após BFS são membros de ciclo
- [ ] **DAG-04**: DAG propaga dirty de forma transitiva — todas as dependências transitivas são incluídas no conjunto de recalculação, ordenadas topologicamente
- [ ] **DAG-05**: DAG suporta mutação em batch (aceita conjunto de células alteradas, executa uma única passagem de topo sort)
- [ ] **DAG-06**: Células em ciclo recebem `#CIRC!` — todas as células do ciclo, não apenas a última visitada

### Evaluator

- [ ] **EVAL-01**: Evaluator percorre vértices em ordem topológica e armazena valor calculado em cache
- [ ] **EVAL-02**: Valores de célula são union tipada: `Number | String | Bool | Error` — operação aritmética sobre Error retorna Error (propagação sem coerção para zero)
- [ ] **EVAL-03**: Tipos de erro: `#DIV/0!`, `#REF!`, `#NAME?`, `#VALUE!`, `#CIRC!`
- [ ] **EVAL-04**: Evaluator suporta recalculação parcial (apenas subgrafo afetado)

### Functions

- [ ] **FUNC-01**: SUM — soma valores numéricos em range ou lista
- [ ] **FUNC-02**: IF — avaliação condicional; `=IF(condição, valor_verdadeiro, valor_falso)`
- [ ] **FUNC-03**: AVERAGE, MIN, MAX — agregações numéricas
- [ ] **FUNC-04**: COUNT — conta células com valor numérico em range
- [ ] **FUNC-05**: AND, OR, NOT — operadores lógicos como funções
- [ ] **FUNC-06**: IFERROR — `=IFERROR(expr, valor_fallback)` ao invés de erro
- [ ] **FUNC-07**: LEN, LEFT, RIGHT — funções de string básicas
- [ ] **FUNC-08**: UPPER, LOWER, TRIM — normalização de strings

### REPL

- [ ] **REPL-01**: Usuário pode definir valor de célula: `A1 = 42` ou `B2 = =SUM(A1:A5)`
- [ ] **REPL-02**: Usuário pode ver valor calculado de célula: `A1` → imprime `42`
- [ ] **REPL-03**: Usuário pode ver fórmula de célula: `?A1` → imprime `=SUM(A1:A5)`
- [ ] **REPL-04**: Usuário pode imprimir grid ASCII com células populadas
- [ ] **REPL-05**: REPL classifica input corretamente: `=` prefix → fórmula; padrão numérico (incluindo 1e5) → número; outros → string; nomes de funções normalizados para maiúsculas
- [ ] **REPL-06**: Watch mode — após cada mudança, REPL imprime automaticamente as células afetadas e seus novos valores

### Debug

- [ ] **DBG-01**: Modo debug/trace — mostra a ordem de avaliação topológica após cada recalculação (quais células foram recalculadas e em que ordem)

### Persistence

- [ ] **PERS-01**: Usuário pode salvar estado da planilha em arquivo JSON; serialização armazena strings de fórmula (nunca valores calculados)
- [ ] **PERS-02**: Usuário pode carregar planilha de arquivo JSON; após carregamento, recalculação completa é executada para derivar todos os valores

---

## v2 Requirements

### Advanced Functions

- **AFUN-01**: VLOOKUP / INDEX+MATCH — lookup em ranges
- **AFUN-02**: Funções de data/hora: TODAY, DATE, DATEDIF (requer tipo Date)

### Named Ranges

- **NRNG-01**: Usuário pode definir range nomeado: `revenue = A1:A12`
- **NRNG-02**: Nomes podem ser usados em fórmulas: `=SUM(revenue)`

### Multi-Sheet

- **MSHT-01**: Suporte a múltiplas sheets com referências cruzadas: `Sheet2!A1`

### Agentic Layer

- **AGNT-01**: Agente de IA pode operar nas células como usuário (ler, escrever, analisar) via API `sheet.get_cell()` / `sheet.set_cell()`

---

## Out of Scope

| Feature | Reason |
|---------|--------|
| Interface web ou GUI | Foco é o motor e o terminal; complexidade desnecessária para o objetivo de aprendizado |
| Import/export Excel (.xlsx) | Complexidade de formato supera o valor de aprendizado; JSON é suficiente |
| Funções voláteis (NOW, RAND, OFFSET) | Requerem tratamento always-dirty especial no DAG; complicam correção; defer v2+ |
| Formatação de células (cores, fontes, bordas) | Pura apresentação; zero valor no motor |
| Biblioteca completa de funções Excel (400+) | Rendimentos decrescentes; funções não implementadas retornam `#NAME?` |
| Array formulas / spill | Requer domínio do motor primeiro |
| Colaboração em tempo real | CRDT; ortogonal ao objetivo de aprendizado |
| Pivot tables | Domínio separado |

---

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| CELL-01 | Phase 1 | Pending |
| CELL-02 | Phase 1 | Pending |
| CELL-03 | Phase 1 | Pending |
| CELL-04 | Phase 1 | Pending |
| PARS-01 | Phase 2 | Pending |
| PARS-02 | Phase 2 | Pending |
| PARS-03 | Phase 2 | Pending |
| PARS-04 | Phase 2 | Pending |
| PARS-05 | Phase 2 | Pending |
| PARS-06 | Phase 2 | Pending |
| DAG-01 | Phase 3 | Pending |
| DAG-02 | Phase 3 | Pending |
| DAG-03 | Phase 3 | Pending |
| DAG-04 | Phase 3 | Pending |
| DAG-05 | Phase 3 | Pending |
| DAG-06 | Phase 3 | Pending |
| EVAL-01 | Phase 4 | Pending |
| EVAL-02 | Phase 4 | Pending |
| EVAL-03 | Phase 4 | Pending |
| EVAL-04 | Phase 4 | Pending |
| FUNC-01 | Phase 4 | Pending |
| FUNC-02 | Phase 4 | Pending |
| FUNC-03 | Phase 4 | Pending |
| FUNC-04 | Phase 4 | Pending |
| FUNC-05 | Phase 4 | Pending |
| FUNC-06 | Phase 4 | Pending |
| FUNC-07 | Phase 4 | Pending |
| FUNC-08 | Phase 4 | Pending |
| REPL-01 | Phase 5 | Pending |
| REPL-02 | Phase 5 | Pending |
| REPL-03 | Phase 5 | Pending |
| REPL-04 | Phase 5 | Pending |
| REPL-05 | Phase 5 | Pending |
| REPL-06 | Phase 5 | Pending |
| DBG-01 | Phase 5 | Pending |
| PERS-01 | Phase 5 | Pending |
| PERS-02 | Phase 5 | Pending |

**Coverage:**
- v1 requirements: 37 total
- Mapped to phases: 37 (complete)
- Unmapped: 0

---
*Requirements defined: 2026-04-13*
*Last updated: 2026-04-13 after roadmap creation*
