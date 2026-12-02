# ADR-002 — Contrato de Hooks e Desacoplamento entre Core e Camada 3rd-Party

- **Status:** Aceito (2026-12-01)
- **Data:** 2026-11-30
- **Contexto:** Atualmente `antigravity-harness-enhancements/hooks/hooks_dispatcher.py` importa módulos internos do Core (`hook_context`, `ceh_core.engine`) via manipulação de `sys.path` com um path hardcoded quebrado (`~/projects/antigravity-clearer-engineering-harness/...`) e sobrescreve `~/.gemini/config/hooks.json`, criando acoplamento frágil.

## Decisão
1. **Core Autônomo:** `clearer-engineering-harness` funciona 100% isolado com seu próprio `hooks.json` e `safety-gate.py`, sem saber da existência de `enhancements`.
2. **Camada 3rd-Party por Contrato Público:** `enhancements` se integra ao Core exclusivamente por uma das duas interfaces versionadas:
   - Pacote Python instalável (`ceh-core` via `pyproject.toml`), ou
   - Variável de ambiente explícita `CEH_PLUGIN_DIR` apontando para o entrypoint público do Core.
3. **Zero Path Hardcoded:** remoção imediata de caminhos absolutos de máquina/usuário (`~/projects/...`) em hooks e scripts.
4. **Posse Clara de `hooks.json`:** `bootstrap-workstation.sh` só desativa hooks do Core quando o modo *Unified Dispatcher* estiver explicitamente habilitado, registrando isso em manifesto auditável pelo `drift-check.sh`.

## Consequências
- Permite evoluir o Core e a camada 3rd-party em ciclos independentes sem quebras silenciosas em runtime.
