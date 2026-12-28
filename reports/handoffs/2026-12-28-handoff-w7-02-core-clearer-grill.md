# HANDOFF — W7-02 Core `clearer-grill` & `ceh-decide` Enxuto — 2026-12-28 00:30

**Destinatário:** Agente de Execução (Antigravity IDE / CLI ou Claude Code) no workspace `/home/nandodev/projects/clearer-engineering-harness`
**Gerado por:** Antigravity (`antigravity_world` — Sessão Governança Onda 7 `W7-01`)
**Projeto:** `clearer-engineering-harness` (Core $H_0$, `v2.4.0` → candidato `v2.5.0`)
**Ordem na Onda 7:** **1º repositório de implementação** (`W7-01` ✅ → **`W7-02` [ESTE]** → `W7-03` → `W7-04`)

---

## 1. Estado
- **Status:** Pronto para iniciar `W7-02` (governança `W7-01` concluída e verificada em `antigravity_world`)
- **Última atividade:** Consolidação de `W7-01` em `antigravity_world` (branch `feat/onda-7-clearer-grill-governance`, commits `abfb612` e `e33f3fd`, `31/31 unittest OK`, `drift-check.sh PASS 9/9`)
- **Commits `OBSERVED`:**
  - `clearer-engineering-harness` (`dev`): `898660e` (`Merge pull request #49 from nandinhos/feat/onda-6-core-evolution`, `v2.4.0`)
  - `antigravity_world` (`feat/onda-7-clearer-grill-governance`): `e33f3fd` (`docs (onda7): mover avaliacao do loop-enginner para backlog CAND-LOOP-01`)
- **Referências normativas a ler antes de codar:**
  - `/home/nandodev/projects/antigravity_world/11-plano-integracao-clearer-grill.md` (v2.2)
  - `/home/nandodev/projects/antigravity_world/docs/specs/2026-12-28-clearer-grill-onda7.md` (`RF-02`, `RF-03`, `INV-01..04`)
  - `/home/nandodev/projects/antigravity_world/ADRs/ADR-004-native-replacement-parity-gate.md`

---

## 2. Tarefa

Derivar a branch `feat/onda-7-clearer-grill` a partir de `dev` (`898660e`) e implementar de forma cirúrgica as entregas **`RF-02`** e **`RF-03`** no Core:

### Parte A — Motor System One (`clearer-engineering/scripts/ceh_decisions.py`)
1. **Evoluir `ROUTER_QUESTIONS` (passe único `~150 ms`, zero round-trips extras):**
   - Incluir `"clearer-grill"` nas opções de `target_skill`;
   - Adicionar `ambiguity_complexity` (`choice`: `NONE | LOW_PARAMETRIC | MEDIUM_BRANCH | HIGH_ARCHITECTURAL`);
   - Adicionar `needs_domain_invariants` (`noul` — detecta domínio stateful, finanças, auth, ciclos de vida críticos ou múltiplos agregados);
   - Adicionar `external_research_tier` (`choice`: `LOCAL_ONLY | NATIVE_FREE | DEEP_EXTERNAL | BROWSER_UI`);
   - Documentar comentário explícito próximo a `ROUTER_QUESTIONS`:
     `# shortcut: teto = 3 ciclos reais exigindo roteamento de pesquisa mid-turn fora do route; gatilho = extrair external_research_tier para subcomando research-route`
2. **Evoluir `run_route()` (Invariantes 6 e 7 — Python detém o controle):**
   - Preservar integralmente as chaves existentes (`recommended_risk_dial`, `recommended_skill`, `requires_clarification`);
   - Calcular e retornar deterministicamente:
     - `grill_mode`: `"FULL" | "LIGHT" | "SKIP"`
       - `"FULL"` se `risk_choice == "HIGH"` ou `recommended_skill == "clearer-grill"` ou `ambiguity_complexity == "HIGH_ARCHITECTURAL"`;
       - `"LIGHT"` se `risk_choice == "MEDIUM"` e (`requires_clarification` ou `ambiguity_complexity == "MEDIUM_BRANCH"` ou `min_confidence < MIN_CONFIDENCE_THRESHOLD`), ou se `ambiguity_complexity == "LOW_PARAMETRIC"` e `requires_clarification`;
       - `"SKIP"` nos demais casos.
     - `recommended_granularity`: `"ATOMIC_1" | "ORTHOGONAL_2" | "PARAMETRIC_3" | "NONE"`
       - `"ATOMIC_1"` se `grill_mode == "FULL"` ou (`grill_mode == "LIGHT"` e `min_confidence < MIN_CONFIDENCE_THRESHOLD`);
       - `"ORTHOGONAL_2"` se `grill_mode == "LIGHT"` e `ambiguity_complexity == "MEDIUM_BRANCH"`;
       - `"PARAMETRIC_3"` se `grill_mode == "LIGHT"` e `ambiguity_complexity == "LOW_PARAMETRIC"`;
       - `"NONE"` se `grill_mode == "SKIP"`.
     - `activate_domain_invariants`: `bool` (`float(needs_domain_invariants.noul) >= NOUL_POSITIVE_THRESHOLD`);
     - `recommended_research_tier`: valor de `external_research_tier.choice` (default `"LOCAL_ONLY"`);
     - `confirm_before_external_spend`: `bool` (`True` quando `recommended_research_tier == "DEEP_EXTERNAL"` e `float(external_research_tier.confidence) < MIN_CONFIDENCE_THRESHOLD`).
3. **Adicionar subcomando `grill-check` (`GRILL_CHECK_QUESTIONS` + `run_grill_check()`):**
   - 5 perguntas `noul` atômicas univariadas sobre um rascunho de spec:
     1. `has_unresolved_ambiguity` (defeito se `noul >= 0.70`)
     2. `has_explicit_out_of_scope` (obrigatório: defeito se `noul < 0.70`)
     3. `has_verifiable_rigid_criteria` (obrigatório: defeito se `noul < 0.70`)
     4. `mixes_implementation_into_rigid` (defeito se `noul >= 0.70`)
     5. `has_internal_contradiction` (defeito se `noul >= 0.70`)
   - Retornar `spec_ready: bool`, `blocking_defects: list[str]`, `low_confidence_flags: list[str]` (Invariante 7: qualquer pergunta com `confidence < 0.75` marca `spec_ready = False`).
   - CLI `grill-check`: aceitar `--spec-file <path>` ou `--text <str>` (mutuamente exclusivos / ao menos 1 obrigatório), retornando `exit 0` se `spec_ready` else `1`.
4. **Paridade offline & saída humana:**
   - Implementar heurísticas determinísticas 100% stdlib em `_eval_fallback_noul` e `_eval_fallback_choice` para todas as novas perguntas (incluindo detecção de `[NEEDS CLARIFICATION]`, seção `FORA DE ESCOPO`, critérios `RIGID`, termos de UI/browser/login → `BROWSER_UI`);
   - Atualizar `HUMAN_LABELS_PT` e `format_human_pt` para `route` e `grill-check`.

### Parte B — Skill Nativa `clearer-grill` & Roteamento
1. **Criar `clearer-engineering/skills/clearer-grill/SKILL.md` (`<= 170` linhas):**
   - Frontmatter `agentskills.io` estritamente compatível com `test_content_schema.py` (`name: clearer-grill`, `description`, `compatibility` string `<= 500` chars, `metadata.version: "1.0.0"`, **sem** `version` no top-level);
   - Documentar as 5 etapas:
     1. *Codebase-First + Memória* (repo `file:line`, `docs/specs/` recentes, `dev-memory` / `.dev-memory/learned-lessons.jsonl`) + slot opcional `EXTERNAL_VERIFY` guiado por `external_research_tier` de `ceh-decide route` (zero acoplamento a Firecrawl no Core);
     2. *Design Tree com Granularidade Adaptativa* (`1` atômica / `1–2` ortogonais / até `3` paramétricas conforme `recommended_granularity`, teto `LOW=0`, `MEDIUM=0–2`, `HIGH<=5` turnos) usando primitiva abstrata `ELICIT_NODE`;
     3. *Artefato Versionável* em **`docs/specs/<YYYY-MM-DD>-<slug>.md`** (obrigatório em `FULL`, opcional em `LIGHT`, omitido em `SKIP`; **nunca** em `.ceh/` por causa de `G9/AL1`) com os 4 blocos: Contexto `OBSERVED`, Tabela da Design Tree (Acertos & Rejeições com evidência), Contrato Congelado (`RIGID`, `FLEXIBLE`, `FORA DE ESCOPO`, `INVARIANTS` condicionais) e Fechamento Pós-Entrega;
     4. *Clarifier Adversarial* (1 passada `Q-XX` priorizada: contrato > regra de negócio > edge case, reaproveitando `ceh-architect` ou `ceh-reviewer` em Goldfish Isolation) + `ceh-decide grill-check` + `ponytail-check`;
     5. *Checkpoint de Aprovação* (`CHECKPOINT_PLAN`) + Fechamento Pós-Entrega conectado ao `learned-lesson`.
   - Incluir tabela declarativa de *Capability-Based Binding* multi-host em 3 níveis (Nível 1 UI estruturada / Nível 2 Texto estruturado / Nível 3 Headless fail-closed).
2. **Atualizar `clearer-engineering/skills/clearer/SKILL.md`:**
   - Adicionar rota para `clearer-grill` em demandas de entrevista, alinhamento de requisitos ou planejamento `HIGH` (e mencionar o sinal `grill_mode` do `ceh-decide route`).
3. **Atualizar `clearer-engineering/skills/clearer-feature/SKILL.md`:**
   - No Passo 2 (`REQUIREMENTS`), referenciar `clearer-grill` quando houver ambiguidade excludente ou risco `HIGH`, padronizar `RIGID`, `FLEXIBLE` e `FORA DE ESCOPO`, e registrar fechamento no spec versionável quando existir.

### Parte C — Testes Comportamentais BDD
- Estender `clearer-engineering/tests/test_ceh_decisions.py` com testes `DADO / QUANDO / ENTÃO` para `run_route()` (incluindo `grill_mode`, `recommended_granularity`, `activate_domain_invariants`, `BROWSER_UI`, `confirm_before_external_spend`, escalada `confidence < 0.75`) e `run_grill_check()` (spec aprovada, spec com `[NEEDS CLARIFICATION]`, sem `FORA DE ESCOPO`, contradição, `LIVE_API` mock + `FALLBACK_OFFLINE` + CLI `--human`).

---

## 3. Constraints Obrigatórios
- **Runtime / Linguagem:** Python `>= 3.10`, **100% stdlib** em `ceh_decisions.py` (`dependencies = []` — proibido instalar pacotes externos).
- **Comandos de teste canônicos:**
  - `python3 -m unittest clearer-engineering/tests/test_ceh_decisions.py clearer-engineering/tests/test_content_schema.py -v`
  - `bash clearer-engineering/tests/run-all-tests.sh`
  - `bash evals/run.sh` (obrigatório `5/5 APROVA`)
  - `bash /home/nandodev/projects/antigravity_world/scripts/drift-check.sh` (obrigatório `PASS 9/9`, `+0 B` em `always_on`)
- **Variáveis de ambiente:** nenhuma obrigatória para testes (suíte roda 100% offline/hermética com `api_key=""` ou transport mockado).
- **Padrão de commits:** Português do Brasil, `<prefixo> (<escopo>): <descrição <= 72 chars>` + corpo em bullets; **proibido** emojis, `Co-Authored-By` ou rodapés de IA.
- **NUNCA fazer:**
  - Nunca criar subcomando `research-route` separado (rejeitado na auditoria Ponytail v5);
  - Nunca acoplar `loop-enginner` ou `*.phases.md` (movido para backlog `CAND-LOOP-01`);
  - Nunca adicionar dependência ou chamada direta ao Firecrawl no Core;
  - Nunca alterar `clearer-engineering/rules/*.md` (`+0 B` estrito em `always_on`);
  - Nunca criar novo subagente em `clearer-engineering/agents/`;
  - Nunca gravar ou editar nada em `.ceh/` (`G9/AL1`);
  - Nunca fazer `git push` para `main` ou sobrescrever `~/.gemini/config/plugins/clearer-engineering/` sem validação integral.

---

## 4. Enums e Tipos Válidos (Copiados Literalmente do Código `OBSERVED`)

De `clearer-engineering/scripts/ceh_decisions.py`:
- `DEFAULT_MODEL = "gemini-decision-2"`
- `NOUL_POSITIVE_THRESHOLD = 0.70`
- `MIN_CONFIDENCE_THRESHOLD = 0.75`
- `CLAIM_CONFIDENCE_THRESHOLD = 0.80`
- `ROUTER_QUESTIONS["risk_dial"]["criteria"]` keys: `"LOW" | "MEDIUM" | "HIGH"`
- `ROUTER_QUESTIONS["target_skill"]["criteria"]` keys atuais: `"clearer-feature" | "clearer-bugfix" | "clearer-refactor" | "clearer-review" | "clearer-audit" | "clearer-map" | "clearer-test" | "learned-lesson"` → **adicionar `"clearer-grill"`**
- Novos enums a declarar literalmente em `ceh_decisions.py`:
  - `ambiguity_complexity`: `"NONE" | "LOW_PARAMETRIC" | "MEDIUM_BRANCH" | "HIGH_ARCHITECTURAL"`
  - `external_research_tier`: `"LOCAL_ONLY" | "NATIVE_FREE" | "DEEP_EXTERNAL" | "BROWSER_UI"`
  - `grill_mode`: `"FULL" | "LIGHT" | "SKIP"`
  - `recommended_granularity`: `"ATOMIC_1" | "ORTHOGONAL_2" | "PARAMETRIC_3" | "NONE"`

De `clearer-engineering/tests/test_content_schema.py` (testes congeladores):
- Frontmatter de `SKILL.md`: `name` == nome do diretório (`clearer-grill`); `description` string não vazia; `version` **proibido** no top-level (usar `metadata.version`); `compatibility` deve ser `str` com `len <= 500`;
- Regex de resolução de referências: `(?<![a-zA-Z0-9_.-])\/(clearer[a-zA-Z0-9_-]*|conselho-seniores|learned-lesson)` — toda menção `/clearer-*` deve apontar para `skills/<nome>/SKILL.md` existente!

---

## 5. Arquivos Permitidos (Whitelist)
- `clearer-engineering/scripts/ceh_decisions.py` (editar)
- `clearer-engineering/skills/clearer-grill/SKILL.md` (criar)
- `clearer-engineering/skills/clearer/SKILL.md` (editar — rota cirúrgica)
- `clearer-engineering/skills/clearer-feature/SKILL.md` (editar — Passo 2 e fechamento)
- `clearer-engineering/tests/test_ceh_decisions.py` (editar — novos testes BDD)

---

## 6. Arquivos Proibidos (Blacklist)
- `clearer-engineering/rules/*.md` (proibido mexer — orçamento `always_on` deve manter `+0 B`)
- `clearer-engineering/agents/*/agent.md` (proibido criar ou alterar subagentes)
- `clearer-engineering/scripts/safety-gate.py`, `ceh_core/*`, `adapters/*` (fora de escopo)
- `clearer-engineering/plugin.json` e `CHANGELOG.md` (não fazer bump de release antes da validação do Probe `W7-04` ou autorização explícita)
- `.ceh/*` (protegido por `G9/AL1`)
- Qualquer arquivo fora de `/home/nandodev/projects/clearer-engineering-harness`

---

## 7. Critério de DONE
- [ ] Branch `feat/onda-7-clearer-grill` criada a partir de `dev` (`898660e`)
- [ ] `ceh_decisions.py` implementa `route` enriquecido + `grill-check` + fallback stdlib + `--human` + `# shortcut:` (sem subcomando `research-route`)
- [ ] `clearer-engineering/skills/clearer-grill/SKILL.md` criado com `<= 170` linhas e aprovado em `test_content_schema.py` (`0` warnings)
- [ ] `clearer/SKILL.md` e `clearer-feature/SKILL.md` atualizados cirurgicamente
- [ ] `python3 -m unittest clearer-engineering/tests/test_ceh_decisions.py clearer-engineering/tests/test_content_schema.py -v` → `exit 0`
- [ ] `bash clearer-engineering/tests/run-all-tests.sh` → `exit 0`
- [ ] `bash evals/run.sh` → `5/5 APROVA` (`exit 0`)
- [ ] `git diff -- clearer-engineering/rules/` estritamente vazio (`+0 B` em `always_on`)
- [ ] Commit(s) limpo(s) em pt-BR (sem emojis/co-author) e `git status --porcelain` vazio; **não** fazer `git push` nem merge em `main` sem autorização

---

## 8. Decisões Já Tomadas (NÃO Redecidir)
1. **Granularidade:** proporcional à complexidade (`1` atômica / `1–2` ortogonais / até `3` paramétricas), dirigida por `ambiguity_complexity` e `confidence < 0.75`.
2. **Sem subcomando `research-route`:** decisão Ponytail já fechada — `external_research_tier` vive dentro de `route`.
3. **Local dos specs:** sempre `docs/specs/<YYYY-MM-DD>-<slug>.md` (nunca `.ceh/specs/`).
4. **Sem `loop-enginner` / `*.phases.md`:** movido para backlog `CAND-LOOP-01` — não incluir nesta entrega.
5. **Multi-host:** via 4 primitivas semânticas (`ELICIT_NODE`, `VERIFY_DECISION`, `PERSIST_SPEC`, `CHECKPOINT_PLAN`) + tabela de 3 níveis de capacidade (sem `if host == ...` nem wrapper PTY).
6. **Firecrawl fora do Core:** Core expõe apenas slot conceitual `EXTERNAL_VERIFY` + `external_research_tier`.

---

## 9. Anti-Patterns a Evitar
- **Quebrar `test_content_schema.py` por menção `/clearer-algo` inexistente:** se mencionar `/grill-me` (slash nativo do Antigravity), ok, mas **nunca** mencione `/clearer-qualquercoisa` sem existir `skills/clearer-qualquercoisa/SKILL.md`!
- **Quebrar monotonicidade em `test_qualification_5_invariants_hermetic`:** no fallback de `route`, prompts claros (`Corrigir bloqueio no safety-gate.py em produção`) precisam manter `min_confidence` estritamente maior que prompts vagos (`Mudar isso ou aquilo?`)! Confira o cálculo de `confidence` das novas perguntas no fallback para não derrubar `r_clear["min_confidence"]`!
- **Escrever `version:` no top-level do `SKILL.md`:** quebra `test_content_schema.py` e `drift-check.sh [8/9]`.
- **Inchar `clearer-grill/SKILL.md` acima de 170 linhas:** manter denso, tabular e cirúrgico.

---

## 10. Próximos Passos
1. Confirmar `git status` limpo em `dev` (`898660e`) e criar branch `git checkout -b feat/onda-7-clearer-grill dev`.
2. Ler `clearer-engineering/scripts/ceh_decisions.py` (seções `ROUTER_QUESTIONS`, `_eval_fallback_*`, `run_route`, `format_human_pt`, `main`) e `test_ceh_decisions.py`.
3. Implementar Parte A (`ceh_decisions.py`) + Parte C (`test_ceh_decisions.py`) e validar com `unittest`.
4. Implementar Parte B (`skills/clearer-grill/SKILL.md`, `clearer/SKILL.md`, `clearer-feature/SKILL.md`) e validar `test_content_schema.py`.
5. Rodar suíte completa (`run-all-tests.sh` + `evals/run.sh` + `diff-audit.sh`), commitar na branch `feat/onda-7-clearer-grill` e devolver o hash do commit + evidências para destravar `W7-03` e `W7-04`.
