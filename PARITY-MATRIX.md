# Matriz de Paridade de Superfícies (`CLI` × `IDE` × `APP Desktop 2.0`)

- **Escopo:** `ST-04` — Paridade entre superfícies do ecossistema Antigravity (`RADAR-02` Fase 1)
- **ADR de Referência:** [ADR-003-paridade-app-ide-cli.md](ADRs/ADR-003-paridade-app-ide-cli.md)
- **Validação Automatizada:** [scripts/drift-check.sh](scripts/drift-check.sh) (`Check [6/6] surface_parity`)
- **Última Validação no APP Desktop 2.0:** `2026-12-15` — cliente **`Antigravity App hub-2.40.1`** (`ANTIGRAVITY_LS_VERSION=hub-2.40.1`, CLI **`agy 1.5.31`**, WSL2 Linux; changelog oficial em `v2.41.0` sob rollout gradual).
- **Política de Evidência:** Apenas estados comprovados por inspeção local, testes ou execução direta são marcados como `OBSERVED`. Qualquer item sem evidência direta na UI do Antigravity Desktop 2.0 é explicitamente marcado como `UNKNOWN`.

---

## 1. Matriz Componente × Superfície

### 1.1 Core (`clearer-engineering-harness`)

| Componente | Caminho Canônico | `CLI` (`agy 1.5.31`) | `IDE` (Antigravity IDE / Workspace) | `APP Desktop 2.0` (`hub-2.40.1`) | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `rules/*.md` | `clearer-engineering/rules/*.md` | `OBSERVED` | `OBSERVED` | `OBSERVED` | `AGENTS.md` enxugado (`4.478 B`, `always_on`) + 6 `*policy.md` em `trigger: model_decision` (`4.071 B`); orçamento `always_on` total em `5.466 / 22.000 B` (`drift-check.sh [3/6]`). |
| `safety-gate.py` | `clearer-engineering/scripts/safety-gate.py` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Executável (`-rwxr-xr-x`); validado ao vivo em `hub-2.40.1` via `hooks_dispatcher.py` (bloqueios reais de `PRODUCTION LOCK`, `FAIL-CLOSED` e `G9/AL1`). |
| `ceh_core.api` | `clearer-engineering/scripts/ceh_core/api.py` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Contrato público importado sem erros pelo `hooks_dispatcher.py` em execução real na sessão `hub-2.40.1` e verificado em `drift-check.sh [6/6]`. |
| `ceh-doctor.sh` | `clearer-engineering/scripts/ceh-doctor.sh` | `OBSERVED` | `OBSERVED` | `OBSERVED (terminal)` | Executável presente (`-rwxr-xr-x`); acessível via terminal integrado na sessão `hub-2.40.1` (sem painel dedicado na UI). |
| `ceh-stop-guard.py` | `clearer-engineering/scripts/ceh-stop-guard.py` | `OBSERVED` | `OBSERVED` | `DISABLED (config)` | Explicitamente `"enabled": false` em `~/.gemini/config/hooks.json` (hooks `Stop` ativos: `ralph-stop-guard` e `antigravity-windows-sync`). |

### 1.2 Enhancements (`antigravity-harness-enhancements`)

| Componente | Caminho Canônico | `CLI` (`agy 1.5.31`) | `IDE` (Antigravity IDE / Workspace) | `APP Desktop 2.0` (`hub-2.40.1`) | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hooks_dispatcher.py` | `~/.gemini/config/hooks/hooks_dispatcher.py` (origem: `hooks/hooks_dispatcher.py`) | `OBSERVED` | `OBSERVED` | `OBSERVED` | Ativo (`unified-guardrails-dispatcher`, `PreToolUse`, incluindo `run_workflow` com AST `top-level await` via `HOOK-OPT-04`) e gravando telemetria ao vivo em `telemetry/runs/2026-12-15-fernando-casa.jsonl`. |
| `context_mode_advisory_router.py` | `~/.gemini/config/hooks/context_mode_advisory_router.py` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Executando na cadeia `elo3_1..elo3_3` em `hub-2.40.1`, confirmado pelos eventos `stage: elo3_3` na telemetria da sessão. |
| `scoped_execution_guard.py` | `~/.gemini/config/hooks/scoped_execution_guard.py` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Integrado à cadeia ativa do `hooks_dispatcher.py` em `~/.gemini/config/hooks/` sem falhas silenciosas. |
| `rules/guardrails-safety.md` | `~/.gemini/config/rules/guardrails-safety.md` (origem: `rules/guardrails-safety.md`) | `OBSERVED` | `OBSERVED` | `OBSERVED` | Carregado no contexto `always_on` da sessão `hub-2.40.1` (`988 B`, sincronizado com o repo). `macos-symlink-resolution.md` em `trigger: glob` (`RULE-OPT-02`). |
| `EXPERIENCE.md` | `antigravity-harness-enhancements/EXPERIENCE.md` | `OBSERVED` | `OBSERVED` | `OBSERVED` | Lido/atualizado diretamente na sessão `hub-2.40.1` (`7` entradas incluindo `RULE-OPT-02` e `HOOK-OPT-04`) e consumido por `dashboard/server.py` e `scripts/radar-check.py`. |

### 1.3 Achados de Superfície no `APP Desktop 2.0` (`hub-2.40.1` / `agy 1.5.31` — 2026-12-15)

1. **PATH & Wrappers (`PASS`):** `$HOME/.gemini/antigravity/bin` é o 1º item do `$PATH`; 7 wrappers verificados (`rtk 0.49.0`, `graphify 0.9.129`, `ceh-decide`, `context-mode`, `agentapi`, `graphify-mcp`, `webm_encoder`).
2. **Hardening `mcp_config.json` `0600` & `run_workflow` (`PASS`):** `~/.gemini/config/mcp_config.json` endurecido para `0600` (comprovado via `stat`, convergente com `agy plugin import` `0600` do `CLI 1.5.31`) via `bootstrap-workstation.sh`; `run_workflow` homologado no `matcher` de `hooks.json` e no `hooks_dispatcher.py` (`HOOK-OPT-04`, `8/8 pytest`).
3. **Ganhos Nativos & Rollout Desktop (`PASS`):** runtime local observado em `ANTIGRAVITY_LS_VERSION=hub-2.40.1` com `agy 1.5.31` (logs incrementais em background, skip de writes SQLite no-op, `cwd` isolado em `scratch/` para hooks sem workspace e fim de injeção indevida de `HTTP_PROXY`/`SSL_CERT_FILE`), enquanto `App v2.41.0` consta publicado no changelog oficial em rollout gradual.

---

## 2. Evidências de Superfície Verificadas Automaticamente (`drift-check.sh [6/6]`)

O check `[6/6]` (`surface_parity`) em [scripts/drift-check.sh](scripts/drift-check.sh) valida de forma determinística e somente leitura:
1. **CLI `agy`:** presença e permissão de execução via `command -v agy` ou `$HOME/.local/bin/agy` (`OBSERVED` em `$HOME/.local/bin/agy`).
2. **Configuração MCP (`mcp_config.json`):** existência de pelo menos um arquivo entre `$HOME/.gemini/antigravity/mcp_config.json` e `$HOME/.gemini/config/mcp_config.json`, exigindo JSON válido em todo arquivo existente (`OBSERVED` em ambos).
3. **Contrato público `ceh_core.api`:** presença de `$ANTIGRAVITY_PROJECTS_DIR/clearer-engineering-harness/clearer-engineering/scripts/ceh_core/api.py` e da cópia instalada em `$HOME/.gemini/config/plugins/clearer-engineering/scripts/ceh_core/api.py` (`OBSERVED`).
4. **APP Desktop 2.0:** reportado explicitamente como `app_desktop_status="UNKNOWN"` sem falhar o script, pois sua validação exige inspeção manual na UI conforme [ADR-003](ADRs/ADR-003-paridade-app-ide-cli.md).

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
- [x] Registrar versão exata do cliente Antigravity Desktop 2.0, data da validação e modelo utilizado ao alterar qualquer célula de `UNKNOWN` para `OBSERVED`. *(Registrado no cabeçalho: `hub-2.40.1` / `agy 1.5.31`, `2026-12-15`, Gemini 4 Carbon.)*
- [ ] **Regra de revalidação obrigatória (ADR-003):** reexecutar este checklist e atualizar esta matriz a cada:
  1. Atualização de versão minor/major do cliente Antigravity (CLI, IDE ou APP Desktop 2.0);
  2. Mudança de geração de modelo principal (para detectar *over-scaffolding* obsoleto);
  3. Alteração estrutural em `hooks.json`, `mcp_config.json`, `ceh_core.api` ou no pacote `antigravity`.
