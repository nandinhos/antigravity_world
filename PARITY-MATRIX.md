# Matriz de Paridade de Superfícies (`CLI` × `IDE` × `APP Desktop 2.0`)

- **Escopo:** `ST-04` — Paridade entre superfícies do ecossistema Antigravity
- **ADR de Referência:** [ADR-003-paridade-app-ide-cli.md](ADRs/ADR-003-paridade-app-ide-cli.md)
- **Validação Automatizada:** [scripts/drift-check.sh](scripts/drift-check.sh) (`Check [6/6] surface_parity`)
- **Política de Evidência:** Apenas estados comprovados por inspeção local, testes ou execução direta são marcados como `OBSERVED`. Qualquer item sem evidência direta na UI do Antigravity Desktop 2.0 é explicitamente marcado como `UNKNOWN`.

---

## 1. Matriz Componente × Superfície

### 1.1 Core (`clearer-engineering-harness`)

| Componente | Caminho Canônico | `CLI` (`agy`) | `IDE` (Antigravity IDE / Workspace) | `APP Desktop 2.0` | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `rules/*.md` | `clearer-engineering/rules/*.md` | `OBSERVED` | `OBSERVED` | `UNKNOWN` | 7 arquivos `.md` presentes (`AGENTS.md`, `coding-policy.md`, `core-engineering.md`, `evidence-policy.md`, `git-safety.md`, `security-policy.md`, `testing-policy.md`); orçamento *always_on* verificado em `drift-check.sh [3/6]`. Carregamento na UI do APP não verificado automaticamente. |
| `safety-gate.py` | `clearer-engineering/scripts/safety-gate.py` | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Executável presente (`-rwxr-xr-x`); acionado via `hooks_dispatcher.py` e validado em CLI/IDE. Comportamento no APP Desktop 2.0 sem evidência direta na UI. |
| `ceh_core.api` | `clearer-engineering/scripts/ceh_core/api.py` | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Contrato público presente e verificado por `drift-check.sh [6/6]`. Consumido pelos scripts Python do harness em CLI/IDE; carregamento indireto no APP não observado. |
| `ceh-doctor.sh` | `clearer-engineering/scripts/ceh-doctor.sh` | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Executável presente (`-rwxr-xr-x`); diagnóstico de linha de comando suportado em CLI e terminal integrado da IDE. Sem integração nativa verificada na UI do APP. |
| `ceh-stop-guard.py` | `clearer-engineering/scripts/ceh-stop-guard.py` | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Executável presente (`-rwxr-xr-x`); integrado ao ciclo de encerramento via hooks em CLI/IDE. Disparo no APP Desktop 2.0 sem evidência direta. |

### 1.2 Enhancements (`antigravity-harness-enhancements`)

| Componente | Caminho Canônico | `CLI` (`agy`) | `IDE` (Antigravity IDE / Workspace) | `APP Desktop 2.0` | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hooks_dispatcher.py` | `~/.gemini/config/hooks/hooks_dispatcher.py` (origem: `hooks/hooks_dispatcher.py`) | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Executável presente, registrado em `~/.gemini/config/hooks.json` e auditado por `drift-check.sh [2/6]` e `[4/6]`. Execução em sessões do APP Desktop 2.0 não observada diretamente. |
| `context_mode_advisory_router.py` | `~/.gemini/config/hooks/context_mode_advisory_router.py` | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Executável presente; roteamento *advisory* validado via dispatcher sem chamadas legadas `context-mode antigravity-cli` (`drift-check.sh [4/6]`). Estado no APP Desktop 2.0 não verificado. |
| `scoped_execution_guard.py` | `~/.gemini/config/hooks/scoped_execution_guard.py` | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Executável presente em `~/.gemini/config/hooks/`; integrado à cadeia de guardas de execução em CLI/IDE. Sem evidência direta na UI do APP. |
| `rules/guardrails-safety.md` | `~/.gemini/config/rules/guardrails-safety.md` (origem: `rules/guardrails-safety.md`) | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Regra global carregada no contexto *always_on* de CLI e IDE; contabilizada no orçamento de bytes (`drift-check.sh [3/6]`). Carregamento no APP Desktop 2.0 não verificado na UI. |
| `EXPERIENCE.md` | `antigravity-harness-enhancements/EXPERIENCE.md` | `OBSERVED` | `OBSERVED` | `UNKNOWN` | Artefato presente no repositório de enhancements (`9164 bytes`); referência operacional de experiência para CLI/IDE. Renderização/uso no APP Desktop 2.0 sem evidência direta. |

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
- [ ] Abrir uma conversa no Antigravity Desktop 2.0 e executar um comando de diagnóstico de ambiente (`echo "$PATH"` e `ls -la ~/.gemini/antigravity/bin/`).
- [ ] Confirmar que `~/.gemini/antigravity/bin/` está presente no `PATH` da sessão ou que os wrappers (`agentapi`, `ceh-decide`, `context-mode`, `graphify`, `graphify-mcp`) respondem sem erro de permissão.

### Passo 2 — Carregamento de `hooks.json`
- [ ] Confirmar que `~/.gemini/config/hooks.json` é lido pelo APP Desktop 2.0 ao iniciar uma sessão.
- [ ] Disparar uma ação controlada que acione `hooks_dispatcher.py` (ex.: comando inofensivo ou leitura de arquivo) e verificar evidência de execução/log sem erro de importação de `ceh_core.api`.
- [ ] Validar que `safety-gate.py`, `context_mode_advisory_router.py`, `scoped_execution_guard.py` e `ceh-stop-guard.py` não geram falhas silenciosas nem bloqueios espúrios.

### Passo 3 — Carregamento de `mcp_config.json`
- [ ] Verificar no painel de ferramentas/MCP do APP Desktop 2.0 qual arquivo de configuração foi carregado (`~/.gemini/antigravity/mcp_config.json` vs. `~/.gemini/config/mcp_config.json`).
- [ ] Confirmar que os servidores MCP configurados inicializam sem erro de parse JSON ou caminho inválido.

### Passo 4 — Sidebar, Regras e Plugins
- [ ] Verificar na barra lateral (sidebar) se conversas, skills e plugins instalados aparecem normalmente após abrir/reiniciar o APP.
- [ ] Confirmar que as regras globais (`~/.gemini/config/rules/guardrails-safety.md` e `clearer-engineering/rules/*.md`) estão ativas no contexto da sessão.

### Passo 5 — Gatilho de Revalidação (Modelo / Cliente)
- [ ] Registrar versão exata do cliente Antigravity Desktop 2.0, data da validação e modelo utilizado ao alterar qualquer célula de `UNKNOWN` para `OBSERVED`.
- [ ] **Regra de revalidação obrigatória (ADR-003):** reexecutar este checklist e atualizar esta matriz a cada:
  1. Atualização de versão minor/major do cliente Antigravity (CLI, IDE ou APP Desktop 2.0);
  2. Mudança de geração de modelo principal (para detectar *over-scaffolding* obsoleto);
  3. Alteração estrutural em `hooks.json`, `mcp_config.json`, `ceh_core.api` ou no pacote `antigravity`.
