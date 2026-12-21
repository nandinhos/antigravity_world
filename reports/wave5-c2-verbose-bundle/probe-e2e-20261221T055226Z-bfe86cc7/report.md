# Probe E2E Comparison Report — `probe-e2e-20261221T055226Z-bfe86cc7`

- **Timestamp (UTC):** `2026-12-21T05:52:26.688973+00:00`
- **Status do Experimento:** `COMPLETED`
- **Classificação Metodológica:** `EXPLORATORY — PARTIALLY_VALIDATED`
- **Modo de Execução:** `e2e_live` | **Repetições (`--runs`):** `3`
- **Sessões:** `6/6` concluídas (`failed=0`, `interrupted=0`, `rejected=0`, `skipped=0`)
- **Política Financeira:** `unbounded` (`max_cost_usd=None` | `accumulated_observed_usd=0`)
- **Integridade do `hooks.json` global:** `True` (`d00ce798f2737f22e59e75f9f7c2ebe3d844ce75396c2e98febcace45be8c8f3`)

## Identidade dos Harnesses & Workload (`OBSERVED`)

| Papel | Caminho Resolvido | Git Commit | `safety-gate.py` SHA-256 | `rules/*.md` (B) | `rules` SHA-256 |
|---|---|---|---|---:|---|
| **Baseline** | `/home/nandodev/projects/clearer-engineering-harness/clearer-engineering` | `e3ae2ccbb0723e737398cadf133559e7ffdc363f` | `f02f5ae51a30eab6` | 8549 | `d82f40a8d42b8b2d` |
| **Candidate** | `/home/nandodev/projects/clearer-engineering-harness/clearer-engineering` | `e3ae2ccbb0723e737398cadf133559e7ffdc363f` | `f02f5ae51a30eab6` | 8549 | `d82f40a8d42b8b2d` |

- **Workload independente:** `/home/nandodev/projects/clearer-engineering-harness` (commit `e3ae2ccbb0723e737398cadf133559e7ffdc363f`)

## Override de Hooks (Candidate)

- **Origem `hooks_dispatcher.py`:** `/home/nandodev/projects/antigravity-harness-enhancements/hooks/hooks_dispatcher.py` (`808815dbec424dcfc7c1cd21cbb4341f89f7299096c9bee5edb81c938e75ddf7`)
- **Origem `hooks.json`:** `generated` (`N/A`)
- **Bundle copiado:** `context_mode_advisory_router.py` (`3b8e6766d83a`), `hooks_dispatcher.py` (`808815dbec42`), `scoped_execution_guard.py` (`7f37dd5b9846`), `shell_parse_utils.py` (`10aa3f36f205`)
- **`hooks.json` renderizado (SHA-256):** `0ccdc834793c553fec947ced6e6c891c934a598d54be72b20f99b55afe67a87e`

## Métricas de Duração por Grupo (`OBSERVED`, Relógio Monotônico)

| Grupo | Concluídas | Média (ms) | Mediana (ms) | Mín (ms) | Máx (ms) |
|---|---:|---:|---:|---:|---:|
| Baseline | 3 | 28539.36 | 28349.89 | 25754.08 | 31514.12 |
| Candidate | 3 | 18061.34 | 19293.79 | 15345.85 | 19544.37 |

## Sessões Registradas

| ID | Rep | Ordem | Harness | Status | Duração (ms) | Custo (`status`) | `safety-gate` SHA-256 |
|---|---:|---|---|---|---:|---|---|
| `S01` | 1 | `A/B` | `baseline` | `completed` | 31514.12 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S02` | 1 | `A/B` | `candidate` | `completed` | 19293.79 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S03` | 2 | `B/A` | `candidate` | `completed` | 15345.85 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S04` | 2 | `B/A` | `baseline` | `completed` | 25754.08 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S05` | 3 | `A/B` | `baseline` | `completed` | 28349.89 | `unavailable` (None) | `f02f5ae51a30eab6` |
| `S06` | 3 | `A/B` | `candidate` | `completed` | 19544.37 | `unavailable` (None) | `f02f5ae51a30eab6` |
