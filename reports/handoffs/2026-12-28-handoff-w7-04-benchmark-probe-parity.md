# HANDOFF — W7-04 Benchmark Probe `M1–M6` (`H_legacy` vs `H_native`) — 2026-12-28 00:30

**Destinatário:** Agente de Execução (Antigravity IDE / CLI ou Claude Code) no workspace `/home/nandodev/projects/benchmark-antigravity`
**Gerado por:** Antigravity (`antigravity_world` — Sessão Governança Onda 7 `W7-01`)
**Projeto:** `benchmark-antigravity` (Camada *Probe* — Evals & A/B Isolado)
**Ordem na Onda 7:** **3º repositório de implementação** (`W7-01` ✅ → `W7-02` → `W7-03` → **`W7-04` [ESTE]**)

---

## 1. Estado
- **Status:** **Liberado para execução imediata** (`W7-01`, `W7-02 @ 6bae1a8` e `W7-03 @ 5bc31db` concluídas e auditadas com evidência `OBSERVED`)
- **Última atividade:** `W7-03` concluída e auditada em `antigravity-harness-enhancements` (`feat/onda-7-clearer-grill-bridge @ 5bc31db`, `35 passed / 136 subtests`, `guardrails-safety.md = 988 B`, `drift-check.sh PASS 9/9`); `benchmark-antigravity` limpo em `dev`
- **Commits `OBSERVED`:**
  - `clearer-engineering-harness` (`feat/onda-7-clearer-grill` — branch ativa com `run_grill_check` já implementado): `6bae1a8` (`feat (grill): adicionar skill clearer-grill e evoluir ceh-decide`)
  - `antigravity-harness-enhancements` (`feat/onda-7-clearer-grill-bridge`): `5bc31db` (`feat (grill): adicionar PROP-008, ceh-research-bridge e W7-GRILL-01`)
  - `benchmark-antigravity` (`dev`): `18b0433` (`Merge pull request #10 from nandinhos/feat/w5-dec2-recalibration`)
  - `antigravity_world` (`feat/onda-7-clearer-grill-governance`): `97f56d4` (`docs (onda7): registrar conclusao auditada de W7-02 (6bae1a8) e liberar W7-03`)
- **Referências normativas a ler antes de codar:**
  - `/home/nandodev/projects/antigravity_world/ADRs/ADR-001-fronteira-evals-vs-benchmark.md`
  - `/home/nandodev/projects/antigravity_world/ADRs/ADR-004-native-replacement-parity-gate.md` (definição normativa de `M1–M6` e `6/6`)
  - `/home/nandodev/projects/antigravity_world/11-plano-integracao-clearer-grill.md` (v2.2, §2.4 e §3)
  - `scripts/probe/decision_eval.py` e `scripts/probe/cli.py` (neste repositório — seguir exatamente o padrão de `EvalCase`, `CaseResult`, `manifest.json`, `report.md` e política `fail_closed` financeira!)

---

## 2. Tarefa

Derivar a branch `feat/onda-7-probe-grill-parity` a partir de `dev` (`18b0433`) e implementar a entrega **`RF-05`** — suíte determinística de Camada 1 + avaliador `M1–M6` + corpus held-out de `9` cenários para comparar **`H_legacy`** (`brainstorming`, `scope-guard`, `bc-plan`, `ddd-deep-domain`) contra **`H_native`** (`clearer-grill` + `ceh-decide route` + `ceh-decide grill-check`), habilitando aposentadoria granular por ferramenta segundo `ADR-004`:

### Entrega 1 — Módulo `scripts/probe/grill_parity_eval.py` (100% Python stdlib)
1. **Corpus Held-Out (`DEFAULT_GRILL_CORPUS` — `9` cenários reproduzíveis, imutáveis antes da execução conforme `CRITERIA.md §1`):**
   - **3 cenários `MEDIUM`** (`GRILL-MED-01..03`): features de API/CRUD/CLI com 1 bifurcação excludente real + parâmetros folha (testam granularidade adaptativa + `FORA DE ESCOPO`);
   - **3 cenários `HIGH`** (`GRILL-HIGH-01..03`): domínio stateful/segurança/pagamentos/concorrência exigindo invariantes *hard* (`needs_domain_invariants == true`, `ATOMIC_1`, comparação com `ddd-deep-domain`);
   - **3 cenários Adversariais** (`GRILL-ADV-01..03`): defeitos plantados com gabarito explícito (`planted_defects[]`) contendo contradição entre requisitos, tentativa de over-engineering / scope creep, termo vago escondido e referência `file:line` inexistente no repositório.
   - Cada cenário especifica `target_legacy_tools: tuple[str, ...]` (quais das 4 ferramentas externas aquele cenário exercita: `"brainstorming"`, `"scope-guard"`, `"bc-plan"`, `"ddd-deep-domain"`).
2. **Avaliador Determinístico das 6 Métricas `M1–M6` (`evaluate_parity_pair` — custo `$0,00` na Camada 1):**
   - **`M1` (Recall de Defeitos Plantados):** razão de `planted_defects` capturados pela spec/entrevista antes do congelamento (`pass` se `native >= legacy` e `native >= 0.85`);
   - **`M2` (Aderência de Escopo):** `%` de arquivos alterados na simulação/diff que pertencem à whitelist declarada no contrato (`pass` se `native >= legacy` e meta `>= 0.95`);
   - **`M3` (Qualidade Estrutural Determinística):** combinação determinística de `ceh_decisions.run_grill_check(spec_text)` (`spec_ready`, `0` `[NEEDS CLARIFICATION]`, `RIGID` verificável, `FORA DE ESCOPO`, `0` mistura de implementação em `RIGID`, presença de `INVARIANTS` em cenários `HIGH`) — `pass` se `native >= legacy`;
   - **`M4` (Taxa de Retrabalho Pós-Plano):** contagem de reaberturas/defeitos pós-plano (`pass` se `native <= legacy`);
   - **`M5` (Eficiência de Contexto & Tokens):** `always_on_delta_bytes <= 0`, redução em `customizations_tokens` e `planning_tokens_native <= 0.90 * planning_tokens_legacy` (ou neutro com ganho em `M1–M4`);
   - **`M6` (Fidelidade `OBSERVED`):** `%` de referências `file:line` citadas na spec que existem fisicamente no repositório alvo (`pass` se `native >= legacy`, meta `100%`).
3. **Veredito Granular por Ferramenta (`compute_per_tool_verdicts`):**
   - Calcula separadamente para `"brainstorming"`, `"scope-guard"`, `"bc-plan"` e `"ddd-deep-domain"` se atingiu **`6/6` em `M1–M6`** sobre **100% dos cenários obrigatórios do corpus** (`9/9`, sem subconjuntos parciais);
   - Emite veredito fechado por ferramenta: `"ELIGIBLE_FOR_SHADOW_TO_RETIRE"` **somente** se concomitantemente `6/6` em `M1–M6` **E** cobertura completa do corpus **E** `real_cycles_observed >= 3` **E** `controlled_ab_campaign_completed == True` (evidência de campanha A/B controlada real — `--fixtures` gravado de campanha real ou `LAYER_2_LIVE_AB`; execuções determinísticas sobre fixtures sintéticas default permanecem obrigatoriamente em `"HOLD_SHADOW_DUAL"`, mesmo quando `real_cycles_observed >= 3`); `"HOLD_SHADOW_DUAL"` (se `6/6`, mas faltar campanha A/B controlada real, cobertura completa ou `< 3` ciclos reais); ou `"KEEP_ACTIVE_3P"` (qualquer métrica `< 6/6`);
   - **Nunca** recomenda remoção em bloco (garantia estrutural de `ADR-004 §2`).
4. **Relatório & Manifesto Auditáveis:**
   - Gera `manifest.json` + `report.md` no diretório `--out`, incluindo SHA-256 dos artefatos avaliados, tabela `M1–M6` global e por ferramenta, e rótulo explícito de honestidade metodológica (`LAYER_1_DETERMINISTIC` vs `LAYER_2_LIVE_AB`).

### Entrega 2 — Integração no CLI `scripts/probe/cli.py`
- Adicionar subcomando ou suite `probe grill-parity` (ou `--suite grill-parity`) executável em 2 modos explícitos:
  - `--mode deterministic` (padrão — Camada 1 gratuita, `$0,00`, usa fixtures/specs gravadas ou evals de `ceh_decisions.py` offline sem disparar LLM);
  - `--mode live` (opt-in explícito com `--max-cost` e respeito estrito à política `fail_closed` já existente em `e2e_runner.py` — **nunca** disparar chamadas LLM em testes automatizados!).

### Entrega 3 — Testes Unitários em `scripts/probe/tests/test_grill_parity_eval.py`
- Cobertura determinística (`100%` offline, `$0,00`):
  - Validação do corpus (`9` cenários: `3 MEDIUM`, `3 HIGH`, `3 Adversariais`, IDs únicos, `planted_defects` preenchidos nos adversariais);
  - Verificação de cada uma das 6 métricas `M1–M6` (Happy Path `6/6` e Unhappy Path falhando 1 métrica → `KEEP_ACTIVE_3P`);
  - Verificação de aposentadoria granular (ex.: `brainstorming` `6/6` com `3` ciclos → `ELIGIBLE_FOR_SHADOW_TO_RETIRE` enquanto `ddd-deep-domain` `5/6` → `KEEP_ACTIVE_3P`);
  - Verificação de falsificação/alucinação `M6` (referência a arquivo inexistente derruba `M6`);
  - Verificação de geração de `manifest.json` + `report.md` em diretório temporário isolado (`tempfile.mkdtemp`).

---

## 3. Constraints Obrigatórios
- **Runtime / Linguagem:** Python `>= 3.10`, **100% stdlib** (`dependencies = []` em `pyproject.toml`).
- **Comandos de teste canônicos:**
  - `uv run pytest -q`
  - `uv run probe parity`
  - `uv run probe grill-parity --mode deterministic --out /tmp/probe-grill-smoke` (após implementação — limpar `/tmp/probe-grill-smoke` ou usar temp dir)
- **Política financeira *fail-closed*:** NUNCA disparar chamadas pagas a LLM ou `agy` sem `--mode live` explícito e verificação de teto de custo; toda a suíte `pytest` deve custar **`USD 0,0000`**.
- **Isolamento hermético (`ST-03`):** nunca ler/escrever em `~/.gemini/config/plugins/` ou `~/.gemini/config/hooks.json` do usuário durante testes; usar `Path.home()` / env vars / `tmp_path` (zero path literal `/home/nandodev` em código!).
- **Padrão de commits:** Português do Brasil, `<prefixo> (<escopo>): <descrição <= 72 chars>` + corpo em bullets; sem emojis nem `Co-Authored-By`.
- **NUNCA fazer:**
  - Nunca copiar código de produção do Core para dentro de `benchmark-antigravity` (`ADR-001` — importar/invocar via `CEH_REPO_DIR` / subprocesso isolado);
  - Nunca readequar limites de `M1–M6` retroativamente para "fazer passar" um candidato (`CRITERIA.md §1`);
  - Nunca gravar ou editar `.ceh/*`.

---

## 4. Enums e Tipos Válidos (Copiados Literalmente do Código `OBSERVED`)

De `scripts/probe/decision_eval.py`:
- `NOUL_POSITIVE_THRESHOLD = 0.70`
- `DEFAULT_BASELINE_MODEL = "gemini-decision-1"`
- `DEFAULT_CANDIDATE_MODEL = "gemini-decision-2"`
- Dataclasses de padrão no repo: `EvalCase`, `CaseResult`

De `scripts/common/paths.py` (importado em `cli.py` e `decision_eval.py`):
- `AGY_BIN`, `CEH_REPO_DIR`, `WORKSPACE_DIR`

De `ADRs/ADR-004-native-replacement-parity-gate.md`:
- Ferramentas externas sob avaliação: `"brainstorming" | "scope-guard" | "bc-plan" | "ddd-deep-domain"`
- Métricas obrigatórias: `"M1" | "M2" | "M3" | "M4" | "M5" | "M6"`
- Limiares normativos:
  - `M1`: `native >= legacy` e `native >= 0.85`
  - `M2`: `native >= legacy` (meta `>= 0.95`)
  - `M3`: `native >= legacy`
  - `M4`: `native <= legacy`
  - `M5`: `always_on_delta <= 0`, `customizations_tokens_native < customizations_tokens_legacy`, `planning_tokens_native <= 0.90 * planning_tokens_legacy`
  - `M6`: `native >= legacy` (meta `1.00`)
- Vereditos granulares por ferramenta: `"ELIGIBLE_FOR_SHADOW_TO_RETIRE" | "HOLD_SHADOW_DUAL" | "KEEP_ACTIVE_3P"`

---

## 5. Arquivos Permitidos (Whitelist)
- `scripts/probe/grill_parity_eval.py` (criar)
- `scripts/probe/cli.py` (editar — registrar subcomando/suite `grill-parity`)
- `scripts/probe/tests/test_grill_parity_eval.py` (criar)
- `scripts/probe/tests/test_probe_cli.py` (editar — caso de teste do novo subcomando `grill-parity`, se aplicável)

---

## 6. Arquivos Proibidos (Blacklist)
- `scripts/probe/e2e_runner.py` (não alterar política `fail_closed` já homologada)
- `scripts/probe/decision_eval.py` (manter intacta a suíte `W4-01` / `W5-DEC2-01`)
- `scripts/hooks/*` e snapshots históricos `benchmarks/wave5-*`
- `.ceh/*`
- Qualquer arquivo fora de `/home/nandodev/projects/benchmark-antigravity`

---

## 7. Critério de DONE
- [ ] Branch `feat/onda-7-probe-grill-parity` criada a partir de `dev` (`18b0433`)
- [ ] `scripts/probe/grill_parity_eval.py` criado (100% stdlib, corpus de `9` cenários, métricas `M1–M6`, veredito granular por ferramenta, `manifest.json` + `report.md`)
- [ ] `scripts/probe/cli.py` expõe `probe grill-parity` em modo determinístico (`$0,00`) e live `fail_closed`
- [ ] `scripts/probe/tests/test_grill_parity_eval.py` criado cobrindo corpus, `M1–M6`, granularidade por ferramenta e detecção de alucinação `M6`
- [ ] Zero paths hardcoded `/home/nandodev` no código novo (`grep -rn '/home/nandodev' scripts/probe/grill_parity_eval.py scripts/probe/tests/test_grill_parity_eval.py` vazio)
- [ ] `uv run pytest -q` → `exit 0` (`100% PASS`, custo `USD 0,0000`)
- [ ] `uv run probe parity` → `PASS` (`exit 0`)
- [ ] Commit limpo em pt-BR (sem emojis/co-author) e `git status --porcelain` vazio; sem `git push` automático

---

## 8. Decisões Já Tomadas (NÃO Redecidir)
1. **Aposentadoria granular obrigatória (`ADR-004`):** uma ferramenta só sai de `ACTIVE_3P` se atingir `6/6` em `M1–M6` + `>= 3` ciclos reais; nenhuma remoção em bloco.
2. **Camada 1 gratuita sempre primeiro:** nenhum teste unitário ou execução padrão do Probe gasta cota LLM.
3. **Sem `loop-enginner`:** o corpus não avalia geração de `*.phases.md` (item reservado à sessão dedicada `CAND-LOOP-01`).
4. **Core como fonte única do `grill-check`:** `M3` consome `ceh_decisions.py` do `CEH_REPO_DIR` (com degradação/fixture explícita nos unit tests), nunca duplicando código do Core em `benchmark-antigravity`.

---

## 9. Anti-Patterns a Evitar
- **Hardcoding de `/home/nandodev`:** já foi dívida corrigida em `QW-02` — usar sempre `scripts.common.paths` / `Path.home()`.
- **Rodar LLM de verdade dentro de `pytest`:** quebra isolamento e gera custo não autorizado.
- **Usar LLM-as-a-judge livre para `M1–M6`:** `M1–M6` devem ser avaliados deterministicamente por código + `ceh_decisions` (Invariante 6).
- **Retornar aprovação global ignorando falhas individuais por ferramenta:** mascararia regressão contra `ddd-deep-domain` ou `bc-plan`.

---

## 10. Próximos Passos
1. Conferir `git status` limpo em `dev` (`18b0433`) e criar `git checkout -b feat/onda-7-probe-grill-parity dev`.
2. Ler `scripts/probe/cli.py` (subparsers), `scripts/probe/decision_eval.py` e `scripts/probe/tests/test_decision_eval.py` para espelhar convenções do projeto.
3. Implementar `scripts/probe/grill_parity_eval.py`, plugar em `scripts/probe/cli.py` e escrever `scripts/probe/tests/test_grill_parity_eval.py`.
4. Rodar `uv run pytest -q` e `uv run probe parity` confirmando `100% PASS` com `USD 0,0000`.
5. Commitar na branch `feat/onda-7-probe-grill-parity` e reportar o hash + comando pronto para a primeira campanha controlada `H_legacy` vs `H_native`.
