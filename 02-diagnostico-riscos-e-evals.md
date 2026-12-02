# 02 — Diagnóstico de Riscos, Over-scaffolding e Auditoria de Evals

**Data:** 2026-11-30  
**Classificação de Evidências:** Fatos diretamente lidos estão marcados como `OBSERVED`; conclusões derivadas como `INFERRED`; ausências como `UNKNOWN`.

---

## 1. Acoplamento e Fragilidade (Prioridade Crítica)

1. **Path Hardcoded Quebrado no Dispatcher (`OBSERVED`):**
   - Em `antigravity-harness-enhancements/hooks/hooks_dispatcher.py:36`, `DEV_CEH_SCRIPTS` aponta para `~/projects/antigravity-clearer-engineering-harness/clearer-engineering/scripts`.
   - O diretório local real é `~/projects/clearer-engineering-harness`. O dispatcher só funciona porque cai silenciosamente no fallback `PLUGIN_CEH_SCRIPTS` (`~/.gemini/config/plugins/clearer-engineering/scripts`).
2. **Acoplamento por Código Interno do Core (`OBSERVED`):**
   - `hooks_dispatcher.py` importa diretamente módulos internos do Core (`hook_context` e `ceh_core.engine`) manipulando `sys.path`.
   - Se o Core renomear `ceh_core.engine.evaluate` ou mudar sua assinatura, a camada 3rd-party (`enhancements`) quebra em runtime sem erro de instalação.
3. **Conflito de Posse sobre `~/.gemini/config/hooks.json` (`OBSERVED`):**
   - O Core declara `ceh-safety-gate` e `ceh-stop-guard` em `clearer-engineering/hooks.json`.
   - O `enhancements` desativa entradas legadas e substitui o `PreToolUse` global pelo `unified-guardrails-dispatcher` em `~/.gemini/config/hooks.json`.
   - Dependendo da ordem entre `install.sh` (Core) e `bootstrap-workstation.sh` (Enhancements), há risco de duplicação ou sobrescrita de hooks.
4. **Mistura de Fontes em `~/.gemini/config/` (`OBSERVED`):**
   - `~/.gemini/config/skills/` mistura skills do Core (via plugin), `sync-telemetry` (symlink para `enhancements`), 7 symlinks para `~/.claude/skills/*` e skills de terceiros (`bc-*`, `graphify`).

---

## 2. Over-scaffolding e Orçamento de Contexto

- **Situação Atual (`OBSERVED`):**
  - A campanha `RULE-OPT-01` no `benchmark-antigravity` já provou que a carga `always_on` havia atingido `40.079 bytes` (causando truncamento ativo em `AGENTS.md`), sendo compactada para `22.798 bytes`.
  - Mesmo após a compactação, o Core ainda carrega 7 arquivos de regras `always_on` + 6 subagentes + 11 skills + 2 regras adicionais de `enhancements` (`guardrails-safety.md` e `macos-symlink-resolution.md`), com **regras de segurança repetidas** entre `security-policy.md`, `git-safety.md` (Core) e `guardrails-safety.md` (Enhancements).
- **Risco Estratégico (`INFERRED`):**
  - Como os modelos evoluem rapidamente, regras excessivamente prescritivas no $H_0$ (*Core*) tendem a virar *over-scaffolding* — limitando modelos mais novos e consumindo tokens fixos por turno.
  - O que é específico de workstation, economia de tokens via RTK/context-mode ou convenção temporária deve viver na camada **3rd-party (`enhancements`)** ou como **skill on-demand**, nunca fixo no $H_0$.

---

## 3. Drift entre Superfícies (APP, IDE e CLI)

- **CLI vs IDE (`OBSERVED`):** ambos leem `~/.gemini/config/`, mas aliases (`ceh`, `ceh-doctor`, `ceh-evals`) existem apenas no shell (CLI), enquanto a IDE depende de `mcp_config.json`, `hooks.json` e `rules/`.
- **APP (`UNKNOWN`):** não existe hoje nenhum teste automatizado ou contrato declarativo que valide o carregamento de plugins, hooks e wrappers (`~/.gemini/antigravity/bin/`) no Antigravity Desktop 2.0 (APP). Qualquer mudança em `package.py` ou `bootstrap-workstation.sh` pode quebrar o APP silenciosamente.

---

## 4. Auditoria do `benchmark-antigravity` (*Probe*)

| Critério (*Harness²* / Google 2026) | Estado Atual (`OBSERVED`) | Lacuna / Ação Necessária |
| :--- | :--- | :--- |
| **Contraste A/B reprodutível (`H0` vs `H_cand`)** | **Parcialmente atendido.** `run_e2e_08_smoke_test.py` usa Projeção Virtualizada de HOME (`setup_virtual_home`) com `hooks.json` isolado. | `plugins/` no HOME virtualizado é symlink direto para `~/.gemini/config/plugins/` — não isola mudanças no Core ($H_0$ vs $H_{cand}$). Além disso, há paths hardcoded (`/home/nandodev/...`). |
| **Separação de camadas (Unitário vs Micro Behavioral vs E2E)** | **Boa base.** Possui testes unitários (`test_elo_3_overwrite.py`), microbenchmarks determinísticos (`HOOK-OPT-01..03`, `SECURITY-OPT-01` com $N=1650$) e E2E (`E2E-08`). | Falta um ponto de entrada único (`uv run probe ...`) e separação formal de *micro behavioral evals* (assertions determinísticas de tool calls/arquivos) em suíte executável por PR. |
| **Execução em lote (*batch evaluations*) e métricas agregadas** | **Atendido nos scripts ad-hoc** (ex.: 30–50 repetições em hooks; 36 sessões em Bloco Latino no E2E-08), com schema JSON (`run-manifest.schema.json`). | Não há CI (`.github/workflows/` ausente) nem orçamento formal de tokens/custo para rodar batches automaticamente. |
| **Fronteira de Evals e Telemetria** | **Borrada:** `evals/run.sh` no Core testa apenas 5 critérios de fumaça do `safety-gate.py`; `enhancements/telemetry/runs/` guarda logs locais de melhoria de tokens; `benchmark-antigravity` guarda campanhas, mas também propostas (`optimizations/proposals/`) e cópias de `hooks_dispatcher.py`. | Definir fronteira limpa (ver `ADR-001`): Core mantém apenas testes unitários/smoke próprios; `enhancements` mantém telemetria estratégica de campo como insumo; `benchmark-antigravity` é a fonte única de *Probe* A/B. |
