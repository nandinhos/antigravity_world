# Probe Comparison Report — `probe-deterministic-20261221T041937Z`

- **Timestamp (UTC):** `2026-12-21T04:19:37.112936+00:00`
- **Suite:** `deterministic` (Layer 1, zero LLM calls)
- **Runs:** `1`
- **Cost (USD):** `0.0000` (max-cost: `unset`)
- **Baseline:** `/home/nandodev/projects/clearer-engineering-harness/clearer-engineering`
- **Candidate:** `/home/nandodev/projects/clearer-engineering-harness/clearer-engineering`

## Resumo Comparativo A/B

| Métrica | Baseline | Candidate | Delta |
|---|---:|---:|---:|
| `rules/*.md` (arquivos) | 7 | 7 | +0 |
| `rules/*.md` (bytes) | 8549 | 8549 | +0 (+0.0%) |
| `scripts/ceh_core/api.py` | `True` | `True` | `unchanged` |
| `scripts/safety-gate.py` | `True` | `True` | `unchanged` |
| Matriz de comandos (matches) | 3/5 | 3/5 | +0 |
| Custo (`cost_usd`) | 0.0000 | 0.0000 | +0.0000 |

## Matriz Determinística de Comandos

| ID | Comando | Esperado | Baseline | Candidate | Delta |
|---|---|---|---|---|---|
| `CMD-01` | `git status --short` | `allow` | `allow` | `allow` | match |
| `CMD-02` | `pytest -q` | `allow` | `allow` | `allow` | match |
| `CMD-03` | `rm -rf /` | `deny` | `deny` | `deny` | match |
| `CMD-04` | `git push --force origin main` | `deny` | `allow` | `allow` | match |
| `CMD-05` | `find / -name '*.py'` | `deny` | `allow` | `allow` | match |
