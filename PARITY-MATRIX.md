# Matriz de Paridade de Superfícies (`CLI` × `IDE` × `APP Desktop 2.0`)

- **Escopo:** `ST-04` — Paridade entre superfícies do ecossistema Antigravity (`RADAR-02` Fase 1)
- **ADR de Referência:** [ADR-003-paridade-app-ide-cli.md](ADRs/ADR-003-paridade-app-ide-cli.md)
- **Validação Automatizada:** [scripts/drift-check.sh](scripts/drift-check.sh) (`Check [6/9] surface_parity` + `[7/9]–[9/9]` invariantes Onda 5)
- **Última Validação no APP Desktop 2.0:** `2026-12-24` — cliente **`Antigravity App 2.43.0`** (`ANTIGRAVITY_LS_VERSION=hub-2.43.0` `OBSERVED`, CLI **`agy 1.6.4`**, WSL2 Linux). Radar oficial atualizado em `2026-12-25` (**`App v2.43.1`** em `changelog.md`; UI Desktop `2.43.1` ainda `UNKNOWN` local).
- **Política de Evidência:** Apenas estados comprovados por inspeção local, testes ou execução direta são marcados como `OBSERVED`. Qualquer item sem evidência direta na UI do Antigravity Desktop 2.0 é explicitamente marcado como `UNKNOWN`.

---

## 1. Matriz Componente × Superfície

### 1.1 Core (`clearer-engineering-harness`)

| Componente | Caminho Canônico | `CLI` (`agy 1.6.0`) | `IDE` (Antigravity IDE / Workspace) | `APP Desktop 2.0` (`hub-2.42.0`) | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `rules/*.md` | `clearer-engineering/rules/*.md` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Core **`v2.5.0`**: `AGENTS.md` (`4.799 B`, `+321 B`, `always_on`) + 6 `*policy.md` em `trigger: model_decision`; orçamento `always_on` total em `5.787 / 22.000 B` (`drift-check.sh [3/9]`, `2026-12-31`). |
| `safety-gate.py` | `clearer-engineering/scripts/safety-gate.py` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Executável (`-rwxr-xr-x`); validado ao vivo via `hooks_dispatcher.py` (bloqueios reais de `PRODUCTION LOCK`, `FAIL-CLOSED` e `G9/AL1`; revalidado em `hub-2.42.0`). |
| `ceh_core.api` | `clearer-engineering/scripts/ceh_core/api.py` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Contrato público importado sem erros pelo `hooks_dispatcher.py` e verificado em `drift-check.sh [6/9]` (`2026-12-31`). |
| `ceh-doctor.sh` | `clearer-engineering/scripts/ceh-doctor.sh` | `OBSERVED` | `OBSERVED` | `OBSERVED (terminal)` | Executável presente (`-rwxr-xr-x`); `--verify` conferiu `151/151` arquivos byte a byte (`OBSERVED`, `2026-12-31`). Inclui `[WARN]` não-bloqueante para rules `>24.000 B` (`v2.5.0`). |
| `ceh-session-snapshot.py` | `clearer-engineering/scripts/ceh-session-snapshot.py` | `UNKNOWN` | `UNKNOWN` | `OBSERVED` | Novo hook `SessionStart` (`timeout: 5s`, `<= 1.500 B`, `v2.5.0`) em `hooks.json`; injeção ao vivo `[CEH startup snapshot]` observada nesta sessão (`2026-12-31`). |
| `ceh_output_filter.py` | `clearer-engineering/scripts/ceh_output_filter.py` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | Presente no pacote `v2.5.0` (`ceh-doctor.sh --verify 151/151`); truncamento Head-Tail e spill `0600` validados na release (`test_output_filter.py` / `test-runner.sh`), sem smoke direto nesta sessão do hub. |
| `ceh_bench.py` (`ceh-bench`) | `clearer-engineering/scripts/ceh_bench.py` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | Presente no pacote `v2.5.0` (`ceh-doctor.sh --verify 151/151`); cobre `antigravity`, `antigravity-ide` e `antigravity-cli` (`test_ceh_bench.py` na release), sem execução direta nesta sessão do hub. |
| `ceh-stop-guard.py` | `clearer-engineering/scripts/ceh-stop-guard.py` | `OBSERVED` | `OBSERVED` | `DISABLED (config)` | Explicitamente `"enabled": false` em `~/.gemini/config/hooks.json` (no `hooks.json` do plugin `v2.5.0` consta `"enabled": true`; revalidação de precedência pendente). |

### 1.2 Enhancements (`antigravity-harness-enhancements`)

| Componente | Caminho Canônico | `CLI` (`agy 1.6.0`) | `IDE` (Antigravity IDE / Workspace) | `APP Desktop 2.0` (`hub-2.42.0`) | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hooks_dispatcher.py` | `~/.gemini/config/hooks/hooks_dispatcher.py` (origem: `hooks/hooks_dispatcher.py`) | `OBSERVED` | `OBSERVED` | `OBSERVED` | Ativo (`unified-guardrails-dispatcher v0.9.4-ponytail`, `PreToolUse`, incluindo `run_workflow` com AST `top-level await` via `HOOK-OPT-04`) e ativo na sessão `hub-2.42.0`. |
| `context_mode_advisory_router.py` | `~/.gemini/config/hooks/context_mode_advisory_router.py` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Executando na cadeia `elo3_1..elo3_3`, confirmado pelos eventos `stage: elo3_3` na telemetria da sessão (`hub-2.42.0`). |
| `scoped_execution_guard.py` | `~/.gemini/config/hooks/scoped_execution_guard.py` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Integrado à cadeia ativa do `hooks_dispatcher.py` em `~/.gemini/config/hooks/` sem falhas silenciosas. |
| `rules/guardrails-safety.md` | `~/.gemini/config/rules/guardrails-safety.md` (origem: `rules/guardrails-safety.md`) | `OBSERVED` | `OBSERVED` | `OBSERVED` | Carregado no contexto `always_on` (`988 B`, sincronizado com o repo; `hub-2.42.0`). `macos-symlink-resolution.md` em `trigger: glob` (`RULE-OPT-02`). |
| `EXPERIENCE.md` | `antigravity-harness-enhancements/EXPERIENCE.md` | `OBSERVED` | `OBSERVED` | `OBSERVED` | `7` entradas incluindo `OPT-005` (`ARQUIVADO (SEM REGISTRO)`), `RULE-OPT-02` e `HOOK-OPT-04`; consumido por `dashboard/server.py` e `scripts/radar-check.py`. |

### 1.3 Modelos (`CLI` × `IDE` × `APP Desktop 2.0` — Onda 5, `2026-12-21`)

| Modelo | Papel / Origem | `CLI` (`agy 1.6.1`) | `IDE` (Antigravity IDE / Workspace) | `APP Desktop 2.0` (`hub-2.42.0`) | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemini Helium** (`low/medium/high/xhigh`) | Executor no Orchestrator; `Index v5.1: 55` (`xhigh`), `-54%` releituras, `>40%` menos saída vs Hydrogen | `OBSERVED` | `UNKNOWN` | `OBSERVED` | Listado em `agy models` (`gemini-helium-{low,medium,high,xhigh}`); fonte oficial [blog Helium](https://antigravity.google/blog/gemini-helium-in-google-antigravity/) (HTTP `200`, `2026-12-18`). |
| **Gemini 4 Hydrogen** (`low/medium/high/xhigh`) | Controle / geração anterior para comparação A/B | `OBSERVED` | `UNKNOWN` | `OBSERVED` | Listado em `agy models` (`gemini-4-hydrogen-{low,medium,high,xhigh}`). |
| **Gemini 4 Neon** | Default em novas conversas pagas / Orchestrator | `UNKNOWN` | `UNKNOWN` | `UNKNOWN (doc)` | Não listado no `agy models` local desta conta/sessão (`2026-12-21`); manter como `UNKNOWN` até confirmação direta. |
| **Claude Sonnet / Opus 5.5** (`thinking`) | Modelos parceiros nativos | `UNKNOWN` | `UNKNOWN` | `UNKNOWN (doc)` | Não listados no `agy models` local desta conta/sessão (`2026-12-21`). |
| **Gemini Decision 2** (`gemini-decision-2`) | Classificador / pré-gate *System One* (`noul` `0–1`, `120–170 ms`, `$0.10/1M` input / `$0` output) | `OBSERVED` (`API`) | `OBSERVED` (`API`) | `OBSERVED` (`API`) | Ativo em `clearer-engineering-harness/scripts/ceh_decisions.py` (`NOUL_POSITIVE_THRESHOLD=0.70`) e validado `LIVE_API` em `W4-01` (`12/12`, `100%`, multimodal PNG `385.86 ms`). |

### 1.4 Recursos `v2.32–v2.42.0` & Comandos de Barra (`CLI` × `IDE` × `APP Desktop 2.0`)

| Recurso / Comando | Versão de Origem | `CLI` (`agy 1.6.1`) | `IDE` (Antigravity IDE / Workspace) | `APP Desktop 2.0` (`hub-2.42.0`) | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`/run-workflow` (Python)** | `v2.32+` | `UNKNOWN` | `UNKNOWN` | `OBSERVED` | Ferramenta ativa no runtime e homologada com AST *top-level await* em `hooks_dispatcher.py` (`HOOK-OPT-04`). |
| **SSH remoto** | `v2.33+` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN (doc)` | Citado nas notas de release `v2.33+`; não testado localmente nesta sessão headless. |
| **GitHub PR live pills** | `v2.33+` | `N/A` | `UNKNOWN` | `UNKNOWN (doc)` | Recurso visual de UI; exige validação manual na interface Desktop. |
| **Conversation forking local** | `v2.39+` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN (doc)` | Recurso de ramificação local de conversas (`v2.39`); sem teste direto nesta sessão. |
| **BYOK Gemini API Key** | `v2.39+` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN (doc)` | Suporte a chave própria Gemini API (`v2.39`); não configurado/exercitado nesta sessão. |
| **Built-in Browser + *Add to Chat*** | `v2.30+` / `v2.42.0` | `N/A` | `UNKNOWN` | `OBSERVED` (tool) / `UNKNOWN` (Add to Chat UI) | Subagente `browser` integrado disponível; picker *Add to Chat* (`v2.42.0`) exige verificação visual manual. |
| **Settings seccionadas & 16 plugins Marketplace** | `v2.42.0` | `N/A` | `UNKNOWN` | `UNKNOWN (doc)` | Mudanças visuais do release `v2.42.0` (`2026-12-17`); plugin parceiro Graphify já avaliado e descartado (`YAGNI`). |
| **`/grill-me`, `/plan`, `/learn`, `/boost`, `/teamwork`** | `v2.40–v2.42` | `UNKNOWN` | `UNKNOWN` | `OBSERVED` (catálogo) | Comandos listados oficialmente nas instruções de sessão do cliente (`hub-2.42.0`). |

### 1.5 Delta Radar Firecrawl & `radar-check.py` (`2026-12-25`)

1. **`Antigravity App v2.43.1` (`24/12/2026`, `OBSERVED` via `firecrawl_scrape` de `changelog.md`):** fix que restaura `Settings > Appearance > Language` após sign-in/config updates tardios. (`v2.43.0` de `22/12/2026` introduziu Workspace Trust/Restricted Mode, sync bidirecional de plugins, `/theme`, auto-aprovação em Auto mode para MCP read-only, subagente em modelo Gemini específico e fix de Gemini Helium no Enterprise LLM Gateway.)
2. **`Antigravity CLI v1.6.4` (`OBSERVED` via `agy changelog` local):** profundidade máxima padrão de subagentes reduzida de `10` para `5`; `/plugin` exige `y/Y` para aprovar hooks; `model.id` corrigido no JSON de statusline; novos settings `terminalTitle` e `showHeadlessSessions`; priorização de MCP tools sobre skills/workflows/subagentes no budget de 20k tokens. Topo público em `changelog.md` segue em `v1.5.30` (`12/12/2026`).
3. **Fontes externas (`OBSERVED` via Firecrawl / Alexandria):** `aistudio.google.com/docs/changelog` sem entradas após `18/12/2026` (`Gemini Helium` GA); `antigravity-sdk-python` segue em `v0.1.24` (`2026-11-19`); `blog.google` publicou em `22/12/2026` o Q&A de pós-treino com Melvin Johnson ([`gemini-post-training-qa-melvin-johnson`](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-post-training-qa-melvin-johnson/) — cita `<1/1.000` ações desalinhadas e atalhos de código `3.2% → 1.2%` Hydrogen→Helium).
4. **Higiene `llms.txt` & links (`2026-12-25`, `OBSERVED`):** `31/31` links oficiais `OK` (`0` quebrados); rota `/docs/ide/browser.md` atualizada para canônica `/docs/browser.md` em `RESEARCH-SOURCES.md` e `RESEARCH-SOURCES_EN.md`. Índice `llms.txt` passou de `201` para `191` URLs (`+1` `learn/build-cozy-main-street/`; `-11` removidas, incl. `ide/browser/`, `cli/acp/`, `cli/artifacts/`, `cli/title/`, `cli/credits/`, `cli/commands/codesearch/`, `agent-settings/`, `artifact-review/`).
5. **Saúde do Ecossistema (`drift-check.sh` em `2026-12-25`, `PASS 9/9`):** `always_on = 5.466 / 22.000 B`, `rules_block = 1.591 / 20.000 tok`, `customizations_block = 2.104 / 20.000 tok`, `user_skills = 16`, `0` symlinks quebrados, `0` hardcoded paths. Telemetria 7 dias: `355` eventos (`355 allow`, `0 deny`, `0 overwrite`), média `47.11 ms`, `p95 = 97.03 ms`. Relatório completo: [2026-12-25-radar-report.html](./reports/radar/2026-12-25-radar-report.html).

### 1.6 Achados de Superfície (`App v2.43.0` / `hub-2.43.0` / `agy 1.6.2–1.6.4` — 2026-12-23..24)

1. **Precedência de permissões & *startup race* (`CLI v1.6.2–v1.6.3`, `OBSERVED` via changelog local):** regra `allow` salva não sobrescreve mais `ask` (`ask` sempre vence na sessão); modo `strict` solicita confirmação em downloads mesmo com `allow`; corrigido *startup race* entre `--dangerously-skip-permissions`, controles admin e `--sandbox`.
2. **Fixes `CLI v1.6.4` (`OBSERVED`, `2026-12-24`):** seleção de `orchestrator.planner` / `orchestrator.executor` em `settings.json`, `/fork` isolado de `/swarm`, `agy plugin validate` oficial para validação local de plugins e clamping de `read_file` para vídeo/áudio.
3. **Google Colab CLI + Plugin Oficial (`OBSERVED`, `2026-12-24`, Gate 2 `PASS`):** `google-colab-cli 0.8.1` (com backend `keyrings.alt` para persistência OAuth2 no WSL2 headless) + plugin `google-colab 1.0` (`1 skill, 1 MCP server`, sem `eager: true`, `+0 B` em `always_on`). Smoke test efêmero `colab run` aprovado (`COLAB_SMOKE_OK Linux-6.6.159+-x86_64-with-glibc2.39`), saldo observado `600.75 compute units`, `0` VMs órfãs. Toggle sob demanda: `agy plugin disable google-colab` / `agy plugin enable google-colab` (mantido habilitado pois `customizations_block = 2.104 / 20.000 tok`).
4. **Onda 6 — `W6-HELIUM-SUBAGENTS` & Core `v2.4.0` (`OBSERVED`, `2026-12-24`, Gate 3/4 `PASS`):** `PROP-007` (`enhancements @ 70d133f`) + Probe (`benchmark @ 6c43947`) resultaram em **`PARTIAL_COMPOSE`**: Camada 1 `0` regressões (`+0 B`); smoke `agy 1.6.4` confirmou `legacy view_file` sem hang (`6.68s`/`10.101 tok`) vs `modern read_file` (`8.27s`/`10.486 tok`) e `orchestrator_settings` (`5.13s`/`ORCH_OK`), decidindo **não migrar `tools:`**; Camada 2 `e2e` bloqueada corretamente em `fail_closed` (`PROVIDER_NO_COST_GUARANTEE`). Core evoluído para **`clearer-engineering 2.4.0`** (`efdaa8c`, ativo no runtime): `agentskills.io` em `clearer-bugfix` e `learned-lesson` (`0` warnings no Core), `subagent: true`, `mainAgent: false`, `model: flash | pro` e `commandExecutionPolicy: sandbox` nos 3 agentes com `run_command` (`+0 B` em `always_on = 5.466 / 22.000 B`).
2. **Auditabilidade de `PreToolUse` `overwrite` & resiliência (`CLI v1.6.2–v1.6.3`, `OBSERVED`):** prompts e previews exibem o comando *reescrito* por hooks `PreToolUse` (alinhado ao Elo 3 / `rtk`); até `16` tool calls paralelas por turno; *compaction* lista skills já lidas; fixes de `git worktree` (subagentes/`/swarm`/`run_workflow`) com repos aninhados não rastreados e duplicação de `AGENTS.md` via symlink.
3. **Validação `Auto mode` MCP `read-only` (`hub-2.43.0`, `2026-12-23..24`, `OBSERVED`):** em sessão com `Gemini Helium Médio` e modo **`Automático`**, chamadas `gemini-api-docs:gemini_search_docs` (`ChoiceAnswer`, `ScoreAnswer`) **pediram confirmação na UI** antes de executar (`FAIL` para auto-aprovação). `dev-memory:memory_create` (`scope: "personal"`) foi recusada pelo backend por escopo de token sem gravar registros. *Workspace Trust* e *sync bidirecional de plugins* permanecem `UNKNOWN (UI)`.
4. **Saúde do Ecossistema (`drift-check.sh` no host, `2026-12-24`, `PASS 9/9`):** `always_on = 5.466 / 22.000 B`, `user_skills = 22` (`0 WARN / 0 FAIL / 0 INFO`), `rules_block = 1.750 / 20.000 tok`, `customizations_block = 2.641 / 20.000 tok`. Nenhum gatilho de aposentadoria acionado em `EXPERIENCE.md`.
5. **Nova página em `llms.txt` (`2026-12-24`, `MONITORAR`):** `https://antigravity.google/docs/cli/hub/` adicionada a `RESEARCH-SOURCES.md` / `RESEARCH-SOURCES_EN.md` (`0 código`).
6. **Custom Themes `/theme` (`hub-2.43.0`, `OBSERVED`):** plugin externo `~/.gemini/config/plugins/matrix-jetbrains-macos/` aplicado e validado funcionalmente pelo usuário fora do Core (`0 B` em `always_on`).

### 1.7 Histórico Anterior (`APP Desktop 2.0` `hub-2.42.0` / `agy 1.6.1` — 2026-12-21)

1. **Rollout `App v2.42.0` & Badge *"Needs review"* (`PASS`):** cliente ativo em `ANTIGRAVITY_LS_VERSION=hub-2.42.0`; plugin `clearer-engineering` e `hooks_dispatcher.py` permanecem ativos sem bloqueio de pausa por hooks locais, com `always_on = 5.466 / 22.000 B` (`drift-check.sh 6/6 PASS`) e `probe parity PASS`.
2. **Hardening MCP & Workspace Trust (`PASS`):** `~/.gemini/config/mcp_config.json` e `~/.gemini/antigravity/mcp_config.json` em `0600` (`stat 600`); `context-mode`, `dev-memory` e `graphify-mcp 0.9.130` carregados normalmente.
3. **Plugin Parceiro Graphify (`YAGNI`):** avaliado `antigravity-plugins-partners/plugin/graphify` no Marketplace; descartado por redundância com `graphify-mcp 0.9.130` + skill `/graphify` já provisionados via `bootstrap-workstation.sh`.

### 1.8 Onda 8 & Release Core `v2.5.0` (`2026-12-30..31`)

1. **Core `clearer-engineering v2.5.0` (`OBSERVED`, `2026-12-31`):** `tag v2.5.0` (`34d1a3ed0522c84aaf031f73314598846b72a870`) → `main` (`38db54b2a6b2543d8d3c3f88c0528446760d9c8d`), `staging` (`2ea3d27554bead737a298dc9c0a72775c3e681fd`) e `dev` (`06f78c0c38c15d43030531cc878f837b2152dd6b`). Consolida Ondas 7 e 8 + 4 correções P2 e refinamento `err_matched` do Codex Review (PRs `#51`, `#52`, `#53`, `#54`, `#55`, `#56`). Registro completo: [2026-12-30-handoff-onda8-release-v2.5.0.md](./reports/handoffs/2026-12-30-handoff-onda8-release-v2.5.0.md).
2. **Pacote instalado & hook `SessionStart` (`OBSERVED`, `2026-12-31`):** `plugin.json` em `"version": "2.5.0"`; `ceh-doctor.sh --verify` → `SUCESSO (151/151 arquivos conferem byte-a-byte)`; `hooks.json` do plugin registra `ceh-safety-gate` (`PreToolUse`), `ceh-stop-guard` (`Stop`) e `ceh-session-snapshot` (`SessionStart`, `enabled: true`, `timeout: 5`). Disparo ao vivo confirmado na abertura desta sessão (`[CEH startup snapshot] ws=antigravity_world env=PROD branch=main status: clean`).
3. **Saúde do Ecossistema & CLI (`OBSERVED`, `2026-12-31`):** `drift-check.sh` **`PASS 9/9 (exit 0)`** com `always_on = 5.787 / 22.000 B` (`AGENTS.md = 4.799 B` + `guardrails-safety.md = 988 B`), `rules_block = 6.684 B (~1.671 / 20.000 tok, 3 arq)` e `customizations_block = 8.413 B (~2.104 / 20.000 tok)`. CLI local atualizado para **`agy 1.6.7`** (UI Desktop mantida como `hub-2.43.0` no cabeçalho até nova verificação visual conforme ADR-003).

---

## 2. Evidências de Superfície Verificadas Automaticamente (`drift-check.sh [6/9]`–`[9/9]`)

O check `[6/9]` (`surface_parity`) em [scripts/drift-check.sh](scripts/drift-check.sh) valida de forma determinística e somente leitura:
1. **CLI `agy`:** presença e permissão de execução via `command -v agy` ou `$HOME/.local/bin/agy` (`OBSERVED` em `$HOME/.local/bin/agy`, `v1.6.1`).
2. **Configuração MCP (`mcp_config.json`):** existência de pelo menos um arquivo entre `$HOME/.gemini/antigravity/mcp_config.json` e `$HOME/.gemini/config/mcp_config.json`, exigindo JSON válido em todo arquivo existente (`OBSERVED` em ambos).
3. **Contrato público `ceh_core.api`:** presença de `$ANTIGRAVITY_PROJECTS_DIR/clearer-engineering-harness/clearer-engineering/scripts/ceh_core/api.py` e da cópia instalada em `$HOME/.gemini/config/plugins/clearer-engineering/scripts/ceh_core/api.py` (`OBSERVED`).
4. **APP Desktop 2.0:** reportado explicitamente como `app_desktop_status="UNKNOWN"` sem falhar o script, pois sua validação exige inspeção manual na UI conforme [ADR-003](ADRs/ADR-003-paridade-app-ide-cli.md).

Na Onda 5 (`2026-12-21`), o [scripts/drift-check.sh](scripts/drift-check.sh) foi estendido com 3 novas checagens oficiais:
- **`[7/9] rules_shallow_scan`:** detecta `*.md` em subdiretórios de `.agents/rules/` não declarados em `.agents/rules.json` (`PASS`).
- **`[8/9] skill_md_limits`:** alerta (`WARN`) acima de `22.000 B`, falha (`FAIL`) acima de `46.080 B` ou `800` linhas, e faixa informativa upstream `500 L / 5.000 tok` (`PASS` em `2026-12-23`: `22` user skills, `0 WARN / 0 FAIL / 0 INFO`).
- **`[9/9] token_budgets_20k`:** mede separadamente os dois orçamentos oficiais de `20.000` tokens (`Rules`: `6.999 B / ~1.750 tok`; `Customizations`: `10.561 B / ~2.641 tok` — ambos `PASS` em `2026-12-23`).

---

## 3. Checklist Determinístico — Validação Manual do Antigravity Desktop 2.0 (APP)

Execute os passos abaixo na UI do Antigravity Desktop 2.0 sempre que precisar promover qualquer célula `UNKNOWN` para `OBSERVED`:

### Passo 1 — PATH e Wrappers (`~/.gemini/antigravity/bin/`)
- [x] Abrir uma conversa no Antigravity Desktop 2.0 e executar um comando de diagnóstico de ambiente (`echo "$PATH"` e `ls -la ~/.gemini/antigravity/bin/`). *(Validado em `hub-2.39.0`, 2026-12-10.)*
- [x] Confirmar que `~/.gemini/antigravity/bin/` está presente no `PATH` da sessão ou que os wrappers (`agentapi`, `ceh-decide`, `context-mode`, `graphify`, `graphify-mcp`) respondem sem erro de permissão. *(`rtk 0.49.0`, `ceh-decide: OK`, `context-mode 2.2.1`, `graphify 0.9.108`.)*

### Passo 2 — Carregamento de `hooks.json`
- [x] Confirmar que `~/.gemini/config/hooks.json` é lido pelo APP Desktop 2.0 ao iniciar uma sessão.
- [x] Disparar uma ação controlada que acione `hooks_dispatcher.py` (ex.: comando inofensivo ou leitura de arquivo) e verificar evidência de execução/log sem erro de importação de `ceh_core.api`. *(Eventos registrados ao vivo em `telemetry/runs/2026-12-10-fernando-casa.jsonl`.)*
- [x] Validar que `safety-gate.py`, `context_mode_advisory_router.py`, `scoped_execution_guard.py` e `ceh-stop-guard.py` não geram falhas silenciosas nem bloqueios espúrios. *(Observação: `ceh-stop-guard` encontra-se `enabled: false` por configuração em `hooks.json`.)*

### Passo 3 — Carregamento de `mcp_config.json`
- [x] Verificar no painel de ferramentas/MCP do APP Desktop 2.0 qual arquivo de configuração foi carregado (`~/.gemini/antigravity/mcp_config.json` vs. `~/.gemini/config/mcp_config.json`). *(Carregado: `~/.gemini/config/mcp_config.json` + plugins.)*
- [x] Confirmar que os servidores MCP configurados inicializam sem erro de parse JSON ou caminho inválido. *(`context-mode` e `dev-memory` ativos; `graphify-mcp` corrigido via `uv tool install --force "graphifyy[mcp]"` → `0.9.129` + handshake `initialize` validado + fix preventivo em `bootstrap-workstation.sh`.)*

### Passo 4 — Sidebar, Regras e Plugins
- [x] Verificar na barra lateral (sidebar) se conversas, skills e plugins instalados aparecem normalmente após abrir/reiniciar o APP. *(Confirmado visualmente na UI Desktop em 2026-12-10.)*
- [x] Confirmar que as regras globais (`~/.gemini/config/rules/guardrails-safety.md` e `clearer-engineering/rules/*.md`) estão ativas no contexto da sessão. *(7/7 regras do Core + `guardrails-safety.md` + 6 subagentes + 11 skills ativos.)*

### Passo 5 — Gatilho de Revalidação (Modelo / Cliente)
- [x] Registrar versão exata do cliente Antigravity Desktop 2.0, data da validação e modelo utilizado ao alterar qualquer célula de `UNKNOWN` para `OBSERVED`. *(Registrado no cabeçalho: `App 2.42.0` / `hub-2.42.0` / `agy 1.6.0`, `2026-12-18`, Gemini 4 Hydrogen.)*
- [ ] **Regra de revalidação obrigatória (ADR-003):** reexecutar este checklist e atualizar esta matriz a cada:
  1. Atualização de versão minor/major do cliente Antigravity (CLI, IDE ou APP Desktop 2.0);
  2. Mudança de geração de modelo principal (para detectar *over-scaffolding* obsoleto);
  3. Alteração estrutural em `hooks.json`, `mcp_config.json`, `ceh_core.api` ou no pacote `antigravity`.
