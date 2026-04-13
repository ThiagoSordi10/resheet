# Technology Stack

**Project:** resheet — spreadsheet calculation engine with terminal REPL
**Researched:** 2026-04-13
**Note:** External search tools unavailable. All findings from training data (cutoff Aug 2025). Confidence levels reflect this.

---

## Language Recommendation: Python

**Verdict: Python 3.12+**

This is a learning project. The goal is to understand DAG evaluation, topological sort, and formula parsing — not to ship production software. Python is the right tool because:

1. The algorithm is the product. Python's syntax overhead is low when implementing graph algorithms — you spend mental effort on the problem, not the language.
2. The parser can be hand-rolled legibly. A Pratt parser or recursive descent parser in Python reads almost like pseudocode. In Rust you fight the borrow checker on recursive AST nodes.
3. The REPL ecosystem is mature and simple. `prompt_toolkit` gives you readline, history, and syntax highlighting in ~10 lines.
4. No compilation step. Faster iteration when exploring the formula evaluation design space.
5. Future AI agent layer (per PROJECT.md) integrates naturally — Python is the de facto language for LLM tooling.

**Confidence: HIGH**

---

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

**Why not Rust:** Rust is excellent for production spreadsheet engines (Ironcalc is Rust). But implementing a recursive AST evaluator in Rust means lifetimes, `Box<dyn>` vs enum AST nodes, arena allocation — all before you've thought about topological sort. The compiler fights you on the exact structures you're learning.

**Why not Go:** No standout parser library. No algebraic data types (interface{}-based AST switching is awkward). Terminal REPL tooling is sparse.

**Why not TypeScript:** Browser-centric tooling ecosystem. Terminal REPL support weak. Python AI integration is stronger for the planned v2 agent layer.

---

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

**Hand-rolling scope:** ~400 lines handles tokenization + parsing for:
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

---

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

---

## Suggested Project Structure

```
resheet/
  engine/
    parser.py       # Tokenizer + recursive descent → AST
    ast_nodes.py    # AST node dataclasses
    evaluator.py    # AST walker → value
    dag.py          # Dependency graph, topo sort, cycle detection
    sheet.py        # Cell store, orchestrates parse → dag → eval
  repl/
    repl.py         # prompt_toolkit loop
    display.py      # rich-based grid renderer
  persistence/
    io.py           # JSON save/load
  tests/
    test_parser.py
    test_dag.py
    test_evaluator.py
    test_sheet.py
```

---

## Future: AI Agent Layer

Per PROJECT.md. Python stack makes v2 natural — LLM SDKs install with pip, agent tools map directly to `sheet.set_cell()` / `sheet.get_cell()`. No FFI or service boundary.

---

## Confidence Summary

| Area | Level |
|------|-------|
| Language recommendation (Python) | HIGH |
| Parser approach (hand-rolled RD) | HIGH |
| REPL stack (prompt_toolkit + rich) | HIGH |
| DAG approach (hand-rolled) | HIGH |
| Language comparison matrix | MEDIUM |
