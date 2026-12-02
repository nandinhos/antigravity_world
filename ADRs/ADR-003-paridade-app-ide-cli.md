# ADR-003 — Estratégia de Paridade entre APP, IDE e CLI

- **Status:** Aceito (2026-12-01)
- **Data:** 2026-11-30
- **Contexto:** O Core empacota para o alvo genérico `antigravity` (`package.py`), o `benchmark-antigravity` testa majoritariamente via CLI (`~/.local/bin/agy`), e o carregamento no Antigravity Desktop 2.0 (APP) não possui validação automatizada (`UNKNOWN`).

## Decisão
1. **Contrato de Superfície:** cada componente de `Core` e `enhancements` declara explicitamente seu suporte em `CLI`, `IDE` e `APP`.
2. **Camada de Verificação:**
   - **CLI e IDE:** validados automaticamente via `drift-check.sh` e *smoke tests* no `benchmark-antigravity`.
   - **APP (Desktop 2.0):** validado por checklist determinístico de carregamento de PATH (`~/.gemini/antigravity/bin/`), `hooks.json` e `mcp_config.json`, marcado como `UNKNOWN` sempre que não houver evidência observada na versão vigente.
3. **Evolução com Modelos:** a matriz de paridade deve ser revalidada a cada atualização relevante do cliente Antigravity ou de geração de modelos, evitando *over-scaffolding* obsoleto.

## Consequências
- Torna visível qualquer *drift* entre superfícies antes de promover alterações para o Core.
