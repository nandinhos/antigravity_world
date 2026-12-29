# SHADOW_DUAL — Relatorio Comparativo Longitudinal

- **Gerado em (UTC):** `2026-12-29T06:41:45.378112+00:00`
- **Ciclos Reais Acumulados:** `4` (`8` bracos)
- **Saude dos Receipts:** `COMPLETE=6` | `ENV_PARTIAL=2` | `INCOMPLETE=0` | `erros=6` | `warnings=8`

## Resumo Acumulado (`H_legacy` vs `H_native` — M5 Legado + M5 v2)

| Metrica | `H_legacy` | `H_native` | Delta / Ratio |
|---|---:|---:|---:|
| `planning_tokens` (M5 legado) | 15297 | 15223 | 0.9952x |
| `spec_tokens` (`ceil(len/4)`) | 15298 | 15223 | 0.9951x |
| `planning_tokens_real` (M5 v2) | N/A | N/A | N/A |
| `session_turns` (M5 v2) | N/A | N/A | N/A |
| `planning_wall_ms` (M5 v2) | N/A | N/A | N/A |
| `diff_lines_added` (M5 v2) | 1218 | 1421 | +203 |
| `diff_lines_deleted` (M5 v2) | 0 | 0 | 0 |
| `post_plan_rework_count` (M4) | 4 | 4 | 0 |
| `goldfish_findings` (`B/H/M/L`) | B:0/H:2/M:3/L:4 | B:0/H:0/M:1/L:2 | - |

## Evolucao por Ciclo Real

| Ciclo | Braco | Status | `always_on` | `cust_tok` | `plan_tok` | `spec_tok` | `turns` | `wall_ms` | `tok_real` | `diff (+/-)` | `rework` | Goldfish (`B/H/M/L`) | Erros |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---:|
| `SD-CYCLE-01` | `H1-LEGACY` | `ENV_PARTIAL` | 5466 | 2104 | 3473 | 3473 | N/A | N/A | N/A | N/A | 0 | N/A | 0 |
| `SD-CYCLE-01` | `H1-NATIVE` | `ENV_PARTIAL` | 5466 | 2104 | 3179 | 3179 | N/A | N/A | N/A | N/A | 0 | N/A | 0 |
| `SD-CYCLE-02` | `H2-LEGACY` | `COMPLETE` | 5466 | 2104 | 4421 | 4422 | N/A | N/A | N/A | N/A | 1 | N/A | 1 |
| `SD-CYCLE-02` | `H2-NATIVE` | `COMPLETE` | 5466 | 2104 | 5084 | 5084 | N/A | N/A | N/A | N/A | 1 | N/A | 0 |
| `SD-CYCLE-03` | `H3-LEGACY` | `COMPLETE` | 5466 | 2104 | 4496 | 4496 | N/A | N/A | N/A | N/A | 1 | N/A | 0 |
| `SD-CYCLE-03` | `H3-NATIVE` | `COMPLETE` | 5466 | 2104 | 3944 | 3944 | N/A | N/A | N/A | N/A | 1 | N/A | 0 |
| `SD-CYCLE-04` | `H4-LEGACY` | `COMPLETE` | 5466 | 2104 | 2907 | 2907 | N/A | N/A | N/A | +1218 / -0 | 2 | B:0/H:2/M:3/L:4 | 3 |
| `SD-CYCLE-04` | `H4-NATIVE` | `COMPLETE` | 5466 | 2104 | 3016 | 3016 | N/A | N/A | N/A | +1421 / -0 | 2 | B:0/H:0/M:1/L:2 | 2 |

## Auditoria de Receipts (Divergencias & Avisos)

- **[AVISO]** `SD-CYCLE-01` / `H1-LEGACY`: RECEIPT_STATUS_MISMATCH: declarado=INCOMPLETE vs calculado=ENV_PARTIAL (MISSING_NODE_MODULES_OR_VENDOR)
- **[AVISO]** `SD-CYCLE-01` / `H1-LEGACY`: UNSPLIT_OBSERVED_REFS: receipt legado usa 'observed_refs' unico; separe em 'base_observed_refs' e 'head_observed_refs'.
- **[AVISO]** `SD-CYCLE-01` / `H1-NATIVE`: RECEIPT_STATUS_MISMATCH: declarado=COMPLETE vs calculado=ENV_PARTIAL (MISSING_NODE_MODULES_OR_VENDOR)
- **[AVISO]** `SD-CYCLE-01` / `H1-NATIVE`: UNSPLIT_OBSERVED_REFS: receipt legado usa 'observed_refs' unico; separe em 'base_observed_refs' e 'head_observed_refs'.
- **[ERRO]** `SD-CYCLE-02` / `H2-LEGACY`: MISMATCH_ALWAYS_ON_BYTES: declarado=6363 vs drift_check=5466
- **[AVISO]** `SD-CYCLE-02` / `H2-LEGACY`: UNSPLIT_OBSERVED_REFS: receipt legado usa 'observed_refs' unico; separe em 'base_observed_refs' e 'head_observed_refs'.
- **[AVISO]** `SD-CYCLE-02` / `H2-NATIVE`: UNSPLIT_OBSERVED_REFS: receipt legado usa 'observed_refs' unico; separe em 'base_observed_refs' e 'head_observed_refs'.
- **[AVISO]** `SD-CYCLE-03` / `H3-LEGACY`: UNSPLIT_OBSERVED_REFS: receipt legado usa 'observed_refs' unico; separe em 'base_observed_refs' e 'head_observed_refs'.
- **[AVISO]** `SD-CYCLE-03` / `H3-NATIVE`: UNSPLIT_OBSERVED_REFS: receipt legado usa 'observed_refs' unico; separe em 'base_observed_refs' e 'head_observed_refs'.
- **[ERRO]** `SD-CYCLE-04` / `H4-LEGACY`: MISMATCH_CUSTOMIZATIONS_TOKENS: declarado=1367 vs drift_check=2104
- **[ERRO]** `SD-CYCLE-04` / `H4-LEGACY`: INVALID_BASE_OBSERVED_REFS: 9 referencia(s) invalida(s) em a3415fcd
- **[ERRO]** `SD-CYCLE-04` / `H4-LEGACY`: INVALID_HEAD_OBSERVED_REFS: 10 referencia(s) invalida(s) em e287a7be
- **[ERRO]** `SD-CYCLE-04` / `H4-NATIVE`: INVALID_BASE_OBSERVED_REFS: 10 referencia(s) invalida(s) em a3415fcd
- **[ERRO]** `SD-CYCLE-04` / `H4-NATIVE`: INVALID_HEAD_OBSERVED_REFS: 7 referencia(s) invalida(s) em 77659527c085af327e46bd1169bdf82cc644c721

## Corpus Held-Out `9/9` (`probe grill-parity`)

- **Run ID:** `probe-grill-parity-deterministic-20261229T035759Z` | **Metodologia:** `LAYER_1_DETERMINISTIC` | **Evidencia:** `SYNTHETIC_BUILTIN`
- **Pares Avaliados:** `9/9`

| Metrica | `H_legacy` | `H_native` | Status |
|---|---:|---:|---|
| `M1` | 0.7273 | 1.0000 | `PASS` |
| `M2` | 1.0000 | 1.0000 | `PASS` |
| `M3` | 1.0000 | 1.0000 | `PASS` |
| `M4` | 3 | 0 | `PASS` |
| `M5` | 32400 | 25920 | `PASS` |
| `M6` | 1.0000 | 1.0000 | `PASS` |

| Ferramenta | Pontuacao | Ciclos Reais | Veredito | Gates Bloqueantes |
|---|---:|---:|---|---|
| `brainstorming` | 6/6 | 3 | `HOLD_SHADOW_DUAL` | MISSING_CONTROLLED_AB_CAMPAIGN |
| `scope-guard` | 6/6 | 3 | `HOLD_SHADOW_DUAL` | MISSING_CONTROLLED_AB_CAMPAIGN |
| `bc-plan` | 6/6 | 3 | `HOLD_SHADOW_DUAL` | MISSING_CONTROLLED_AB_CAMPAIGN |
| `ddd-deep-domain` | 6/6 | 2 | `HOLD_SHADOW_DUAL` | MISSING_CONTROLLED_AB_CAMPAIGN, INSUFFICIENT_REAL_CYCLES |
