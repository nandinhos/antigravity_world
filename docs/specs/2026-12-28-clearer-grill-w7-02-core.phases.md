# Plano de Fases — W7-02: Core `clearer-grill` e `ceh-decide` Enxuto (`clearer-engineering-harness`)

- **Repositório alvo:** `clearer-engineering-harness` (derivar branch `feat/onda-7-clearer-grill` a partir de `dev`)
- **Especificação de referência:** `/home/nandodev/projects/antigravity_world/docs/specs/2026-12-28-clearer-grill-onda7.md`
- **Comando de validação canônico:** `bash clearer-engineering/tests/run-all-tests.sh` e `bash evals/run.sh`
- **Restrições invioláveis:** `+0 B` em `clearer-engineering/rules/*.md` (`always_on`), zero dependência externa (100% Python stdlib), zero escrita em `.ceh/`, zero subagente novo, zero acoplamento com Firecrawl.

## Phase 1: Motor System One em ceh_decisions.py e Testes Comportamentais

Objetivo: evoluir `ceh-decide route` em passe único (conectando complexidade à granularidade e roteamento de pesquisa sem criar subcomando `research-route` separado) e adicionar o subcomando `grill-check` com fallback determinístico 100% stdlib em `clearer-engineering/scripts/ceh_decisions.py`, mantendo 100% de retrocompatibilidade com a suíte existente.

Contexto e caminhos:
- Código: `clearer-engineering/scripts/ceh_decisions.py`
- Testes: `clearer-engineering/tests/test_ceh_decisions.py`
- Regras:
  - Em `ROUTER_QUESTIONS`: incluir `"clearer-grill"` em `target_skill`; adicionar `ambiguity_complexity` (`choice`: `NONE`, `LOW_PARAMETRIC`, `MEDIUM_BRANCH`, `HIGH_ARCHITECTURAL`), `needs_domain_invariants` (`noul`) e `external_research_tier` (`choice`: `LOCAL_ONLY`, `NATIVE_FREE`, `DEEP_EXTERNAL`, `BROWSER_UI`).
  - Documentar o atalho `# shortcut: teto = 3 ciclos reais exigindo roteamento mid-turn fora do route; gatilho = extrair external_research_tier para subcomando research-route` próximo ao `ROUTER_QUESTIONS`.
  - Em `run_route()`: calcular deterministicamente em Python (Invariante 6 e 7) `grill_mode` (`FULL | LIGHT | SKIP`), `recommended_granularity` (`ATOMIC_1 | ORTHOGONAL_2 | PARAMETRIC_3 | NONE`), `activate_domain_invariants` (`bool`), `recommended_research_tier` e `confirm_before_external_spend` (`True` quando `DEEP_EXTERNAL` com `confidence < 0.75`), preservando todas as chaves já existentes (`recommended_risk_dial`, `recommended_skill`, `requires_clarification`).
  - Adicionar `GRILL_CHECK_QUESTIONS` (5 perguntas `noul`: `has_unresolved_ambiguity`, `has_explicit_out_of_scope`, `has_verifiable_rigid_criteria`, `mixes_implementation_into_rigid`, `has_internal_contradiction`), `run_grill_check(spec_text)` retornando `spec_ready`, `blocking_defects` e `low_confidence_flags`, suporte CLI `grill-check` (`--spec-file` ou `--text`, exit 0 se `spec_ready` else 1), avaliadores correspondentes no `_deterministic_fallback_evaluator` (stdlib-only) e rótulos em `HUMAN_LABELS_PT` / `format_human_pt`.
- Verificação: `python3 -m unittest clearer-engineering/tests/test_ceh_decisions.py -v` e `bash clearer-engineering/tests/run-all-tests.sh`.

- [ ] `clearer-engineering/scripts/ceh_decisions.py` inclui `"clearer-grill"`, `ambiguity_complexity`, `needs_domain_invariants` e `external_research_tier` em `ROUTER_QUESTIONS`, e `run_route()` retorna `grill_mode`, `recommended_granularity`, `activate_domain_invariants`, `recommended_research_tier` e `confirm_before_external_spend` mantendo todas as chaves anteriores
- [ ] `clearer-engineering/scripts/ceh_decisions.py` implementa `GRILL_CHECK_QUESTIONS`, `run_grill_check()`, subcomando CLI `grill-check` (`--spec-file` / `--text`), suporte completo em `_deterministic_fallback_evaluator` (100% stdlib) e formatação `--human` em pt-BR
- [ ] `clearer-engineering/scripts/ceh_decisions.py` não cria subcomando `research-route` separado e contém comentário `# shortcut:` com teto e gatilho explícitos
- [ ] `clearer-engineering/tests/test_ceh_decisions.py` cobre Happy Path, Unhappy Path (escalada `confidence < 0.75` e spec com `[NEEDS CLARIFICATION]` / contradição / sem `FORA DE ESCOPO`), Edge Case (`external_research_tier == BROWSER_UI` e `confirm_before_external_spend`) e modo offline para `run_route()` e `run_grill_check()`
- [ ] A execução de `python3 -m unittest clearer-engineering/tests/test_ceh_decisions.py -v` retorna exit code 0 com todos os testes verdes

## Phase 2: Skill Nativa clearer-grill, Roteamento e Conformidade Completa do Core

Objetivo: criar a skill agnóstica `clearer-engineering/skills/clearer-grill/SKILL.md` e integrá-la ao dispatcher (`skills/clearer/SKILL.md`) e ao fluxo de feature (`skills/clearer-feature/SKILL.md`), passando integralmente na suíte do Core, no validador de schema e nos smoke-evals sem adicionar 1 byte em `always_on`.

Contexto e caminhos:
- Criar: `clearer-engineering/skills/clearer-grill/SKILL.md`
- Editar: `clearer-engineering/skills/clearer/SKILL.md`, `clearer-engineering/skills/clearer-feature/SKILL.md`
- Não alterar: `clearer-engineering/rules/*.md` (`+0 B` em `always_on`), `clearer-engineering/agents/*/agent.md` (zero novo subagente).
- Requisitos do `clearer-engineering/skills/clearer-grill/SKILL.md`:
  - Frontmatter `agentskills.io` válido em `test_content_schema.py`: `name: clearer-grill` (igual ao diretório), `description` clara, sem `version` no top-level (usar `metadata.version: "1.0.0"`), `compatibility` string `<= 500` chars.
  - Tamanho estrito `<= 170` linhas (muito abaixo do limite informativo de `500` linhas).
  - Contém as 5 etapas: (1) *Codebase-First + Memória* (`docs/specs/` + `dev-memory` / `.dev-memory/learned-lessons.jsonl`) + slot opcional `EXTERNAL_VERIFY` guiado por `ceh-decide route`; (2) *Design Tree* com granularidade proporcional (`1` atômica / `1–2` ortogonais / até `3` paramétricas) usando primitiva abstrata `ELICIT_NODE`; (3) Artefato versionável **`docs/specs/<YYYY-MM-DD>-<slug>.md`** (nunca `.ceh/`) com tabela de Acertos & Rejeições, `RIGID`, `FLEXIBLE`, `FORA DE ESCOPO`, `INVARIANTS` condicionais e plus opt-in **`docs/specs/<YYYY-MM-DD>-<slug>.phases.md`** neutro (`## Phase N:`, tasks `- [ ]` verificáveis por estado, autocontidas, zero dependência de wrapper); (4) 1 passada *Clarifier* adversarial (`Q-XX`) + `ceh-decide grill-check` + `ponytail-check`; (5) `CHECKPOINT_PLAN` + fechamento pós-entrega conectado ao `learned-lesson`.
  - Contém tabela declarativa de *Capability-Based Binding* em 3 níveis (UI estruturada / Texto estruturado / Headless fail-closed).
- Verificação: `python3 -m unittest clearer-engineering/tests/test_content_schema.py -v`, `bash clearer-engineering/tests/run-all-tests.sh` e `bash evals/run.sh`.

- [ ] `clearer-engineering/skills/clearer-grill/SKILL.md` existe com `<= 170` linhas, frontmatter `agentskills.io` válido (`name: clearer-grill`, sem `version` top-level, `compatibility` string `<= 500` chars) e documenta granularidade adaptativa, `ceh-decide`, `docs/specs/`, plus opt-in `*.phases.md`, binding multi-host de 3 níveis, slot `EXTERNAL_VERIFY` e loop `learned-lesson`
- [ ] `clearer-engineering/skills/clearer/SKILL.md` inclui rota explícita para `clearer-grill` em demandas de entrevista, alinhamento de requisitos ou planejamento `HIGH`
- [ ] `clearer-engineering/skills/clearer-feature/SKILL.md` referencia `clearer-grill` no Passo 2 (`REQUIREMENTS`) e padroniza `RIGID`, `FLEXIBLE`, `FORA DE ESCOPO` e fechamento no spec versionável
- [ ] Nenhum arquivo em `clearer-engineering/rules/*.md` foi modificado (`git diff -- clearer-engineering/rules/` vazio) e nenhum novo diretório de subagente foi criado em `clearer-engineering/agents/`
- [ ] A suíte completa (`bash clearer-engineering/tests/run-all-tests.sh`) e os smoke-evals (`bash evals/run.sh`) passam com exit code 0 e `5/5` critérios aprovados
