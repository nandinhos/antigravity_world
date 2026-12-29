# 13 — Fechamento do Lote 1 (`SD-CYCLE-01..03`) & Protocolo `SHADOW_DUAL` v2 (Long-Horizon)

- **Data:** 2026-12-29
- **Status:** `HOLD_SHADOW_DUAL` *(Lote 1 encerrado e auditado; pronto para Lote 2 com `blind problem brief` e validador v2)*
- **Torre de Controle:** `antigravity_world` (`docs/onda-7-shadow-dual-batch1-and-gaps`, derivada de `main @ 006b340`)
- **Referências Canônicas:** [12-contrato-ciclos-shadow-dual.md](12-contrato-ciclos-shadow-dual.md) · [ADR-004](ADRs/ADR-004-native-replacement-parity-gate.md) · [report.html](reports/probe/onda7-shadow-dual-verdict/report.html) · [manifest.json](reports/probe/onda7-shadow-dual-verdict/manifest.json)

---

## 1. Fechamento Auditado do Lote 1 (`SD-CYCLE-01..03`)

- **Escopo executado:** `3` ciclos reais × `2` braços isolados (`LEGACY` vs `NATIVE`) = **`6/6` execuções** em `fluentia` (`main @ d9ea4a4`) e `dev-memory-laravel` (`feat/skills-hub-tiers @ 7530d6f`), com ordem alternada obrigatória (`01`: `legacy→native`, `02`: `native→legacy`, `03`: `legacy→native`).
- **Probe:** `uv run probe grill-parity --mode deterministic` (`LAYER_1_DETERMINISTIC`, `campaign_ab: false / SYNTHETIC_BUILTIN`, **`USD 0.0000`** apenas para o Probe; as 6 sessões reais consumiram cota normal de agente).

| Métrica | `LEGACY` | `NATIVE` | Leitura `OBSERVED` |
|---|---:|---:|---|
| **`grill-check` simétrico (`SPEC_READY`)** | `1/3` (`64,3%` / `60,2%` / `91,3%`) | **`3/3`** (`77,3%` / `91,6%` / `95,9%`) | Vitória do `NATIVE` em clareza de `RIGID` |
| **Aderência de escopo (`M2`)** | `100%` (`3/3`) | `100%` (`3/3`) | **Empate** (`6/6`, `0` *scope creep*) |
| **Insertions totais (`+`)** | `3150` | `2671` | **`−479`** (`−475` líq. · `−483` bruto) |
| **Código de produção (`+ / -`, líq.)** | `+1289 / -168` (`1121`) | `+1164 / -164` (`1000`) | **`−125` add / `−121` líq. (`−9,7%`)** |
| **Testes / Specs (`+`)** | `1327` / `534` | `1167` / `340` | `−160` testes / `−194` specs |
| **`M5` (`ceil(len(spec_text)/4)`)** | `12390` tok | `12207` tok | **`0,9852x > 0,90x` → `FAIL`** (`01`: `0,9153x`, `02`: `1,1500x`, `03`: **`0,8772x`**) |

### Veredito Granular (`ADR-004`)
| Ferramenta | Ciclos Reais | Probe (`LAYER_1`) | Veredito | Motivo |
|---|---:|---:|---|---|
| `brainstorming` | `3 / >= 3` | `6/6` | **`HOLD_SHADOW_DUAL`** | `M5` real `0,9852x > 0,90x` + falta campanha `9/9 CONTROLLED_AB` |
| `scope-guard` | `3 / >= 3` | `6/6` | **`HOLD_SHADOW_DUAL`** | `M2` empate `100%`, `M5` `0,9852x` + falta `9/9` real |
| `bc-plan` | `3 / >= 3` | `6/6` | **`HOLD_SHADOW_DUAL`** | `M5` `0,9852x` + ressalva `CAND-LOOP-01` + falta `9/9` real |
| `ddd-deep-domain` | `2 / >= 3` | `6/6` | **`HOLD_SHADOW_DUAL`** | Apenas `2` ciclos `HIGH` aplicáveis (`SD-CYCLE-02`, `03`) + falta `9/9` real |

---

## 2. Entregas de Fechamento dos 3 Repositórios Irmãos (`OBSERVED`)

| Frente | Repositório | Branch @ SHA | Verificação | Estado |
|---|---|---|---|---|
| **A (`EXPERIENCE.md`)** | `antigravity-harness-enhancements` | `docs/onda-7-hold-shadow-dual-cycle-01-03 @ c217e04` | `35 passed, 136 subtests` · `drift-check PASS 9/9` (`+0 B always_on`) | Commitado (sem push/merge) |
| **B (Segurança `HIGH #2`)** | `dev-memory-laravel` | `fix/mcp-couple-check-status @ 6fb0395` *(de `fec8bee`)* | `21 passed (353 assertions)` · `pint passed` · `graphify` atualizado | Commitado (sem push/merge) |
| **C (Validador v2 & M5 v2)** | `benchmark-antigravity` | `feat/shadow-dual-receipt-validator-v2 @ 2f70508` | `85 passed in 4.76s` · smoke nos 6 recibos reais | Commitado (sem push/merge) |

> **Governança preservada:** `graphify-mcp 0.9.130` mantido local (sem plugin parceiro); **release Core `v2.5.0` permanece bloqueada até pós-`S5`**; as **4 skills externas seguem 100% ativas em paralelo**.

---

## 3. Os 6 Gaps Metodológicos `OBSERVED` & Estado de Mitigação

| # | Gap `OBSERVED` no Lote 1 | Mitigação | Estado |
|---|---|---|---|
| **1** | **Handoff pré-mastigado:** linhas `OBSERVED`, bifurcação `DT-01` e lista de testes já vinham prontos, comprimindo a diferença real entre os braços. | Adotar **`blind problem brief`** (§4 abaixo) no Lote 2. | Especificado |
| **2** | **`M5` mede tamanho da spec, não custo real:** `H2-NATIVE` gastou `+15%` de spec mas passou no `grill-check` (`91,6%` vs `60,2%`) e escreveu `−114` linhas. | Campos opcionais **`M5 v2`** (`spec_tokens`, `session_turns`, `planning_wall_ms`, `planning_tokens_real`, `diff_lines_added/deleted`, `goldfish_findings_by_severity`). | Implementado em `2f70508` |
| **3** | **`observed_refs` misturando base e `HEAD`:** `H2-NATIVE` citou 2 ranges pós-edição (`bfe3285`). | Separar **`base_observed_refs`** (`base_commit`) e **`head_observed_refs`** (`HEAD`), validados via `git show`. | Implementado em `2f70508` |
| **4** | **`always_on_bytes` autodeclarado:** `H2-LEGACY` registrou `6363` (`rules_block.bytes`) em vez de `5466` (`always_on_budget.total_bytes`). | Leitura autoritativa direta de `drift-check.sh --json` (`MISMATCH_ALWAYS_ON_BYTES`). | Implementado em `2f70508` |
| **5** | **`receipt_status` autodeclarado:** sem `node_modules` em `fluentia`, `H1-LEGACY` marcou `INCOMPLETE` e `H1-NATIVE` marcou `COMPLETE`. | Classificação determinística **`COMPLETE` \| `ENV_PARTIAL` \| `INCOMPLETE`**. | Implementado em `2f70508` |
| **6** | **Amostra curta + `0` campanha `9/9` live:** `3` ciclos de `2–4` arquivos não exercitam navegação profunda, decisões encadeadas e retrabalho real. | Rodar Lote 2 longitudinal em tarefas reais longas (8–20 arquivos, 2+ decisões acopladas) + campanha `9/9 CONTROLLED_AB` quando orçamento permitir. | Aberto (Lote 2) |

---

## 4. Contrato do Lote 2 — Formato `blind problem brief`

> **Template literal canônico (`SD-CYCLE-05+`):** [TEMPLATE-blind-problem-brief-v2.md](reports/handoffs/TEMPLATE-blind-problem-brief-v2.md) *(inclui JSON literal `Evidence Receipt V2`, gate obrigatório `validate-receipt --strict` e regra de timeout/fallback para `ceh-reviewer`)*.

Para cada ciclo real `SD-CYCLE-04+` (mantendo ordem alternada e sessões limpas isoladas):

1. **O que o handoff PODE conter:**
   - Repositório, `base_commit`, nome da branch do braço e `arm_id`;
   - **Objetivo de negócio** e critérios de aceitação funcionais/não-funcionais;
   - **Blacklist de segurança/escopo** (ex.: sem migrations destrutivas, sem segredos, sem push/merge);
   - Protocolo exclusivo do braço (fluxo nativo **ou** fluxo legado, **zero** menção ao outro braço) + esquema do `Evidence Receipt v2` validado por `probe validate-receipt`.
2. **O que o handoff NÃO PODE conter:**
   - Linhas `arquivo:linha` pré-selecionadas (cada braço deve descobrir sozinho);
   - Árvore de decisões ou bifurcação `DT-01` pronta;
   - Lista pronta de casos de teste ou nomes de helpers/métodos internos.
3. **Validação obrigatória de cada recibo (antes de entrar no consolidado):**
   ```bash
   cd /home/nandodev/projects/benchmark-antigravity
   uv run probe validate-receipt \
     --receipt <caminho-do-receipt.json> \
     --repo-root <caminho-do-repo-alvo> \
     --drift-check-script /home/nandodev/projects/antigravity_world/scripts/drift-check.sh \
     --strict
   ```
4. **Consolidação longitudinal:**
   ```bash
   cd /home/nandodev/projects/benchmark-antigravity
   uv run probe longitudinal-report \
     --receipts-dir /home/nandodev/projects/antigravity_world/reports/probe/receipts \
     --corpus-manifest /home/nandodev/projects/antigravity_world/reports/probe/onda7-shadow-dual-verdict/manifest.json \
     --out /home/nandodev/projects/antigravity_world/reports/probe/longitudinal
   ```
