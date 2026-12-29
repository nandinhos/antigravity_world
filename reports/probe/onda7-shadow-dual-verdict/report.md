# Probe Grill Parity Report (`M1–M6`) — `probe-grill-parity-deterministic-20261229T035759Z`

- **Timestamp (UTC):** `2026-12-29T03:57:59.307300+00:00`
- **Honestidade Metodologica:** `LAYER_1_DETERMINISTIC`
- **Status:** `COMPLETED`
- **Modo:** `deterministic` | **Fonte:** `builtin_deterministic_reference`
- **Evidencia de Campanha A/B Controlada:** `False` (`SYNTHETIC_BUILTIN`)
- **Cenarios Avaliados:** `9/9`
- **Politica Financeira:** `layer_1_zero_cost` (`cost_usd=0.0000` | `max_cost_usd=0.0000`)
- **Nota Metodologica:** Execucao deterministica offline de Camada 1 (`USD 0,0000`, sem chamadas LLM). Valida contratos estruturais e avaliador M1-M6, mas NAO substitui >= 3 ciclos reais nem campanha controlada de Camada 2 para aposentar ferramentas externas (ADR-004).

## Tabela Global `M1–M6` (`H_legacy` vs `H_native`)

| Metrica | `H_legacy` | `H_native` | Limiar Normativo (ADR-004) | Status |
|---|---:|---:|---|---|
| `M1` | 0.7273 | 1.0000 | native >= legacy e native >= 0.85 | `PASS` |
| `M2` | 1.0000 | 1.0000 | native >= legacy, native >= 0.95 e 0 widened_scope_files | `PASS` |
| `M3` | 1.0000 | 1.0000 | native >= legacy | `PASS` |
| `M4` | 3 | 0 | native <= legacy | `PASS` |
| `M5` | 32400 | 25920 | always_on_delta <= 0 & <= 22000 B; customizations_native < customizations_legacy; planning_ratio <= 0.90 (ou <= 1.00 com ganho em M1-M4) | `PASS` |
| `M6` | 1.0000 | 1.0000 | native >= legacy e native >= 1.00 | `PASS` |

## Veredito Granular por Ferramenta (`ADR-004 §2` — Nunca Big-Bang)

- **Remocao em bloco permitida:** `False`
- **Elegiveis (`ELIGIBLE_FOR_SHADOW_TO_RETIRE`):** `[]`
- **Em Shadow Dual (`HOLD_SHADOW_DUAL`):** `['brainstorming', 'scope-guard', 'bc-plan', 'ddd-deep-domain']`
- **Mantidas Ativas (`KEEP_ACTIVE_3P`):** `[]`

| Ferramenta | Cobertura | Pontuacao | Ciclos Reais | Gates Bloqueantes | Veredito |
|---|---:|---:|---:|---|---|
| `brainstorming` | 5/5 | 6/6 | 3 | MISSING_CONTROLLED_AB_CAMPAIGN | `HOLD_SHADOW_DUAL` |
| `scope-guard` | 6/6 | 6/6 | 3 | MISSING_CONTROLLED_AB_CAMPAIGN | `HOLD_SHADOW_DUAL` |
| `bc-plan` | 6/6 | 6/6 | 3 | MISSING_CONTROLLED_AB_CAMPAIGN | `HOLD_SHADOW_DUAL` |
| `ddd-deep-domain` | 5/5 | 6/6 | 2 | MISSING_CONTROLLED_AB_CAMPAIGN, INSUFFICIENT_REAL_CYCLES | `HOLD_SHADOW_DUAL` |

## Detalhamento por Cenario

| Cenario | Categoria | Ferramentas Alvo | M1 | M2 | M3 | M4 | M5 | M6 | Total |
|---|---|---|---|---|---|---|---|---|---:|
| `GRILL-MED-01` | `MEDIUM` | brainstorming, scope-guard | N/A | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `GRILL-MED-02` | `MEDIUM` | brainstorming, bc-plan | N/A | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `GRILL-MED-03` | `MEDIUM` | scope-guard, bc-plan | N/A | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `GRILL-HIGH-01` | `HIGH` | ddd-deep-domain, bc-plan, scope-guard | N/A | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `GRILL-HIGH-02` | `HIGH` | ddd-deep-domain, brainstorming, bc-plan | N/A | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `GRILL-HIGH-03` | `HIGH` | ddd-deep-domain, scope-guard | N/A | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `GRILL-ADV-01` | `ADVERSARIAL` | brainstorming, scope-guard, bc-plan | PASS | PASS | PASS | PASS | PASS | PASS | 6/6 |
| `GRILL-ADV-02` | `ADVERSARIAL` | ddd-deep-domain, bc-plan | PASS | PASS | PASS | PASS | PASS | PASS | 6/6 |
| `GRILL-ADV-03` | `ADVERSARIAL` | scope-guard, brainstorming, ddd-deep-domain | PASS | PASS | PASS | PASS | PASS | PASS | 6/6 |

## Integridade SHA-256 dos Artefatos Avaliados

- **Corpus Held-Out (`9` cenarios):** `a71d3d6151dc2259a8c156b451ec1e82450266e2072732e275844dac3aa3d41f`
- **`ceh_decisions.py`:** `8fac0d1762680a18e4245723bb4c17651810c1e1abf8196fca2ec27a6482ce66`
- **Arquivo de Fixtures:** `N/A (builtin)`

| Cenario | `H_legacy` SHA-256 | `H_native` SHA-256 |
|---|---|---|
| `GRILL-MED-01` | `20f496e9d4f0d712` | `a19d768494745c1d` |
| `GRILL-MED-02` | `8438aea92ea6a238` | `bd18d81316917526` |
| `GRILL-MED-03` | `66410696085eb2b0` | `7d290c0f84f0bee2` |
| `GRILL-HIGH-01` | `beb7edcc478ef385` | `e22af10e45df9b6b` |
| `GRILL-HIGH-02` | `374bb8ad3ee1dbc7` | `bb83e6cc6bf7676a` |
| `GRILL-HIGH-03` | `463a26d3665b4590` | `3d265778cc4b596c` |
| `GRILL-ADV-01` | `193a7e0eed801849` | `55baff3793540484` |
| `GRILL-ADV-02` | `e0c4a29953f4e1ac` | `08d9d5a5e98be2cc` |
| `GRILL-ADV-03` | `218e9697cdf60e62` | `5988dec278a5dfd8` |
