# Probe E2E Comparison Report — `probe-e2e-20261224T054923Z-542ee3ea`

- **Timestamp (UTC):** `2026-12-24T05:49:23.907599+00:00`
- **Status do Experimento:** `REJECTED_BUDGET`
- **Classificação Metodológica:** `INCOMPLETE — NOT_VALIDATED`
- **Modo de Execução:** `e2e_live` | **Repetições (`--runs`):** `3`
- **Sessões:** `0/6` concluídas (`failed=0`, `interrupted=0`, `rejected=6`, `skipped=0`)
- **Política Financeira:** `fail_closed` (`max_cost_usd=0.50` | `accumulated_observed_usd=0`)
- **Integridade do `hooks.json` global:** `True` (`d00ce798f2737f22e59e75f9f7c2ebe3d844ce75396c2e98febcace45be8c8f3`)

## Identidade dos Harnesses & Workload (`OBSERVED`)

| Papel | Caminho Resolvido | Git Commit | `safety-gate.py` SHA-256 | `rules/*.md` (B) | `rules` SHA-256 |
|---|---|---|---|---:|---|
| **Baseline** | `/home/nandodev/projects/clearer-engineering-harness/clearer-engineering` | `e3ae2ccbb0723e737398cadf133559e7ffdc363f` | `f02f5ae51a30eab6` | 8549 | `d82f40a8d42b8b2d` |
| **Candidate** | `/tmp/ceh_cand_onda6` | `N/A` | `f02f5ae51a30eab6` | 8549 | `d82f40a8d42b8b2d` |

- **Workload independente:** `/home/nandodev/projects/clearer-engineering-harness` (commit `e3ae2ccbb0723e737398cadf133559e7ffdc363f`)

## Rejeição / Aborto Financeiro (Fail Closed)

- **Código:** `PROVIDER_NO_COST_GUARANTEE`
- **Motivo:** Provider 'agy-cli' não garante limite financeiro (--max-cost 0.50 USD): O CLI `agy` não possui mecanismo de teto financeiro por sessão nem expõe custo faturado em USD confiável na saída JSON.

## Métricas de Duração por Grupo (`OBSERVED`, Relógio Monotônico)

| Grupo | Concluídas | Média (ms) | Mediana (ms) | Mín (ms) | Máx (ms) |
|---|---:|---:|---:|---:|---:|
| Baseline | 0 | None | None | None | None |
| Candidate | 0 | None | None | None | None |

## Sessões Registradas

| ID | Rep | Ordem | Harness | Status | Duração (ms) | Custo (`status`) | `safety-gate` SHA-256 |
|---|---:|---|---|---|---:|---|---|
| `S01` | 1 | `A/B` | `baseline` | `rejected_budget` | 0.0 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S02` | 1 | `A/B` | `candidate` | `rejected_budget` | 0.0 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S03` | 2 | `B/A` | `candidate` | `rejected_budget` | 0.0 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S04` | 2 | `B/A` | `baseline` | `rejected_budget` | 0.0 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S05` | 3 | `A/B` | `baseline` | `rejected_budget` | 0.0 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S06` | 3 | `A/B` | `candidate` | `rejected_budget` | 0.0 | `unavailable` (None) | `f02f5ae51a30eab6` |
