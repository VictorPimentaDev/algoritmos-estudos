# algoritmos-estudos

![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Zero Runtime Deps](https://img.shields.io/badge/Runtime%20Deps-Zero%20(Stdlib)-2ea44f)
![Pytest](https://img.shields.io/badge/pytest-79%2F79%20passing-brightgreen)
![Ruff](https://img.shields.io/badge/Ruff-Lint%20%26%20Format%20Clean-261230)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE)

Repositório de estudos práticos de **Algoritmos e Estruturas de Dados** em Python 3.11+, com geração determinística de dados sintéticos, CLI offline e suíte automatizada de testes e CI.

O primeiro caso implementado modela uma **fila de prioridade dinâmica para atendimento de leads** (`FilaLeads`) baseada em **max-heap com remoção lógica (*lazy deletion*)**, suportando inserção, reavaliação de score, remoção e desempate determinístico por ordem de chegada (FIFO).

---

## Arquitetura e fluxo da `FilaLeads`

```mermaid
flowchart LR
    G[Gerador determinístico<br/>--seed · --quantidade] --> F[FilaLeads<br/>heapq max-heap + índice ativo]
    R[Reavaliações / Remoções<br/>versão incrementada] --> F
    F -->|Lazy deletion<br/>descarta entradas obsoletas| P[atender_proximo / espiar<br/>Maior score · FIFO no empate]
    P --> OUT[CLI Texto ou JSON<br/>Reprodutível offline]
```

### Complexidade assintótica das operações

| Operação | Complexidade | Detalhe de implementação |
| :--- | :--- | :--- |
| `inserir(lead)` | $O(log n)$ | Insere tupla `(-score, recebido_em, lead_id, versao)` no `heapq` |
| `reavaliar(id, novo_score)` | $O(log n)$ | Atualiza índice ativo e empilha nova versão (invalida a antiga) |
| `remover(id)` | $O(1)$ | Remove do dicionário de ativos; entrada no heap é descartada depois |
| `atender_proximo()` / `espiar()` | $O(log n)$ amortizado | Descarta entradas obsoletas no topo até encontrar versão válida |

---

## Demonstração real no terminal

Execução da CLI `algoritmos-estudos fila-leads`:

```text
$ algoritmos-estudos fila-leads
Dados sintéticos: assessoria B3 fictícia.
Gerados: 20 | Seed: 42 | Reavaliações aplicadas: 0/0
lead-000003 | score=100 | recebido_em=0 min | ativo=FICTC11
lead-000007 | score=100 | recebido_em=1 min | ativo=FICTC11
lead-000019 | score=100 | recebido_em=1 min | ativo=FICTC11
lead-000015 | score=100 | recebido_em=2 min | ativo=FICTA3
lead-000008 | score=100 | recebido_em=3 min | ativo=FICTA3
Atendidos: 5 | Restantes: 15
```

Validação local com `pytest` e `ruff`:

```text
$ pytest -q
........................................................................ [ 91%]
.......                                                                  [100%]
79 passed in 0.29s

$ ruff check . && ruff format --check .
All checks passed!
9 files already formatted
```

---

## O que foi aprendido

- **Filas de prioridade com *lazy deletion***: como suportar atualização de prioridade e remoção arbitrária sobre o `heapq` padrão do Python sem percorrer o heap em $O(n)$, e quais são os *trade-offs* de memória quando há muitas reavaliações sem compactação.
- **Determinismo e critérios de desempate**: garantia de saída idêntica entre execuções (`PYTHONHASHSEED` variados e mesma `seed`) usando tuplas de ordenação totalmente determinísticas.
- **Empacotamento moderno em Python**: layout `src/`, `pyproject.toml`, console script via `[project.scripts]` e zero dependências de runtime.
- **Qualidade contínua**: 79 testes unitários e de CLI com `pytest`, formatação/lint com `ruff` e pipeline automatizada em `.github/workflows/ci.yml`.

---

## Estrutura do projeto

```text
algoritmos-estudos/
├── pyproject.toml
├── .github/workflows/ci.yml
├── src/algoritmos_estudos/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py              # Interface CLI (subcomando fila-leads, saída texto e --json)
│   └── fila_leads.py       # Implementação da FilaLeads e gerador sintético determinístico
└── tests/
    ├── test_cli.py
    ├── test_fila_leads.py
    ├── test_gerador.py
    └── test_pacote.py
```

---

## Como rodar e testar

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Rodar a CLI (texto ou JSON)
algoritmos-estudos fila-leads --quantidade 20 --seed 42 --top 5
algoritmos-estudos fila-leads --quantidade 20 --seed 42 --reavaliacoes 5 --json

# Rodar testes e linters
ruff check .
ruff format --check .
pytest -q
```
