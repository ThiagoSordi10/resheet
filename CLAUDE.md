<!-- GSD:project-start source:PROJECT.md -->
## Project

**resheet**

Uma spreadsheet engine construída para aprendizado, com foco no motor de cálculo baseado em grafo de dependências. Exposta via REPL no terminal com sintaxe de fórmulas compatível com Excel/Sheets (=SUM, =IF, etc.). Futuramente, um agente de IA pode operar sobre as células como um usuário — lendo, escrevendo e transformando dados.

**Core Value:** O grafo de dependências funciona corretamente: quando uma célula muda, exatamente as células dependentes são recalculadas, na ordem certa, sem ciclos, sem recálculos desnecessários.

### Constraints

- **Aprendizado**: Construir do zero onde possível — o objetivo é entender, não apenas fazer funcionar
- **Terminal first**: UI via REPL; sem dependências de browser/framework UI no escopo v1
- **Linguagem**: A ser decidida — deve favorecer clareza na implementação do DAG e performance razoável
<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->
## Technology Stack

## Language Recommendation: Python
## Language Comparison Matrix
| Criterion | Python | Rust | Go | TypeScript |
|-----------|--------|------|----|------------|
| Learning focus: algorithm visible? | HIGH — minimal noise | LOW — borrow checker on recursive AST dominates | MEDIUM — verbose but clear | MEDIUM — type gymnastics for union AST nodes |
| Parser hand-rolling legibility | HIGH | MEDIUM — `nom`/`pest` add abstraction | MEDIUM — verbose | MEDIUM — discriminated unions require boilerplate |
| Terminal REPL quality | HIGH (`prompt_toolkit`) | MEDIUM (`rustyline`) | LOW (no equivalent) | LOW (Node REPL is basic) |
| Future AI agent integration | HIGH — native Python LLM ecosystem | LOW — requires FFI or separate service | LOW | MEDIUM — JS LLM SDKs exist but less mature |
| DAG implementation clarity | HIGH — hand-roll cleanly | HIGH — ownership semantics fit graphs well | HIGH — clear struct-based | MEDIUM |
| Formula eval correctness testing | HIGH — `pytest` readable | HIGH | MEDIUM | MEDIUM |
| Startup / iteration speed | HIGH | LOW (compile cycle) | MEDIUM | LOW (ts-node overhead) |
## Recommended Stack
### Core Language
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| Python | 3.12+ | Runtime | Structural pattern matching (match on AST node types) makes evaluator clean; no `isinstance` chains |
### Parser
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| Hand-rolled recursive descent | — | Formula parser | This IS the learning objective. `parse_expr()` → `parse_term()` → `parse_factor()` is how you learn parsing. Do not skip this with a library. |
| `lark` (reference only) | 1.x | Grammar-first comparison | LALR/Earley parser generator; useful to compare against your hand-rolled implementation. Not for primary use. |
- Operator precedence (`+`, `-`, `*`, `/`, `^`)
- Cell references: `A1`, `A1:B3`
- Function calls: `=SUM(A1:B3, C1)`, `=IF(A1>0, B1, C1)`
- String and number literals
### DAG / Dependency Engine
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| Hand-rolled DAG | — | Dependency tracking + topo sort + cycle detection | Core learning objective. Kahn's algorithm or DFS topo-sort is ~30 lines in Python with dict-based adjacency list. |
| `networkx` (reference only) | 3.x | Test validation | Cross-check your topo-sort output in tests, not as production dependency. |
### Terminal REPL
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| `prompt_toolkit` | 3.x | REPL input handling | Multi-line input, history, key bindings, syntax highlighting hooks. Standard Python terminal UI library. |
| `rich` | 13.x | Output formatting | Cell grid rendering, colored errors, table display. Zero-config pretty printing. |
### Testing
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| `pytest` | 8.x | Unit and integration tests | Standard. Formula eval correctness is the primary QA surface. |
### Persistence
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| JSON (stdlib) | — | Save/load spreadsheet state | Cells are a dict keyed by address. JSON is trivial, human-readable, debuggable. |
## What NOT to Use
| Category | Rejected Option | Why |
|----------|----------------|-----|
| Parser | `pyparsing` | Hides grammar, adds dependency, slow |
| Parser | `antlr4` | Java-centric toolchain, heavyweight |
| Parser | `ply` (PLY Lex-Yacc) | Dated API, not actively maintained |
| DAG | `networkx` as primary | Hides the algorithm you're learning |
| REPL | Python `cmd` module | No history, no styling |
| REPL | `ipython` / Jupyter | Wrong tool for custom DSL REPL |
| Language | Rust | Right for production, wrong for learning |
| Language | Go | Weak parser/REPL ecosystem |
| Language | TypeScript | Browser-centric, weak terminal ecosystem |
## Suggested Project Structure
## Future: AI Agent Layer
## Confidence Summary
| Area | Level |
|------|-------|
| Language recommendation (Python) | HIGH |
| Parser approach (hand-rolled RD) | HIGH |
| REPL stack (prompt_toolkit + rich) | HIGH |
| DAG approach (hand-rolled) | HIGH |
| Language comparison matrix | MEDIUM |
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->
## Project Skills

No project skills found. Add skills to any of: `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`, or `.github/skills/` with a `SKILL.md` index file.
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
