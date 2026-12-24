# Handoff Multi-LLM — Onda 6 Concluída & Paridade 65/65 (`catalogo.json`)

## 1. Cabeçalho Gate 0
- **Data:** `2026-12-24`
- **Origem:** Antigravity (`Gemini Helium`) — `/home/nandodev/projects/antigravity_world`
- **Destinatário:** Agente Duet (Claude / `antigravity-hub/catalogo.json`)
- **Objetivo:** Sincronizar os `65` IDs do índice do Duet com o estado real pós-Onda 6 (`Core v2.4.0`, `agy 1.6.4`, Google Colab oficial homologado e `W6-HELIUM-SUBAGENTS`).
- **Política de Orçamento:** `+0 B` em `always_on` (`5.466 / 22.000 B` preservado).

## 2. Estado & Commits `OBSERVED` (4 Repositórios)
| Repositório | Branch | Commit HEAD | Resumo |
| :--- | :--- | :--- | :--- |
| `antigravity_world` | `feat/onda-6-p1-governance-and-validators` | `430471b` *(+ consolidação Fase 5)* | `2e79fa8` (validador YAML + MCP eager), `e128d95` (`OPERATIONAL-GUIDE.md` + `agy 1.6.4`), `430471b` (homologação Colab) |
| `clearer-engineering-harness` | `feat/onda-6-core-evolution` | `efdaa8c` | `5ae46c6` (`agentskills.io` em 2 skills), `371c729` (6 subagentes `PROP-007`, sem migrar `tools:`), `efdaa8c` (release `2.4.0`, **ativo no runtime**) |
| `antigravity-harness-enhancements` | `feat/onda-6-prop-007-helium-subagents` | `70d133f` | `0ff6283` (`PROP-007`), `70d133f` (`W6-HELIUM-SUBAGENTS` em `EXPERIENCE.md`). Branch de telemetria `dev-security-opt-01-p01` preservada intacta |
| `benchmark-antigravity` | `feat/onda-6-probe-helium-subagents` | `6c43947` | Camada 1 (`deterministic`, USD `0,00`), smoke `agy 1.6.4` (`tools:` + `orchestrator`), Camada 2 (`REJECTED_BUDGET / PROVIDER_NO_COST_GUARANTEE` em `fail_closed`) |

**Métricas `drift-check.sh --json` pós-Fase 4 (`PASS`, `exit 0`):**
- `always_on_budget`: `5.466 / 22.000 B` (`core=4.478`, `enhancements=988`, `+0 B`).
- `rules_block`: `6.363 B (~1.591 / 20.000 tok)` *(caiu de `6.999 B / ~1.750 tok`)*.
- `customizations_block`: `8.413 B (~2.104 / 20.000 tok)` *(caiu de `10.561 B / ~2.641 tok`)*.
- `user_skills_checked`: `16` *(caiu de `22` após desduplicação das 6 skills HyperFrames/mídia; `0 WARN / 0 FAIL / 0 INFO`)*.
- `frontmatter_warnings` em `clearer-engineering/skills/`: **`0`** *(restam apenas `14` em user skills externas fora do Core)*.
- `mcp_servers.eager_servers`: **`[]`**.

## 3. Gates Executados (`4/4 PASS`)
- **Gate 1 (P1):** `PASS` (`drift-check.sh 9/9`, `24/24 unittest OK`, `GEMINI.md` higienizado, 6 skills duplicadas removidas, `docs/OPERATIONAL-GUIDE.md` publicado).
- **Gate 2 (Google Colab):** `PASS` (`google-colab-cli 0.8.1` com `--with keyrings.alt` no WSL2 headless + plugin oficial `google-colab 1.0`, `COLAB_SMOKE_OK Linux-6.6.159+-x86_64-with-glibc2.39`, saldo `600.75 compute units`, `0` VMs órfãs).
- **Gate 3 (`Propose → Probe` Helium):** `PASS` (`PARTIAL_COMPOSE` em `PROP-007` + `EXPERIENCE.md`).
- **Gate 4 (Core `v2.4.0`):** `PASS` (`clearer-engineering 2.4.0` instalado no runtime, `0` warnings no Core, `+0 B` em `always_on`).

## 4. Correções Factuais Oficiais para Incorporar ao `catalogo.json`
1. **`api-remotos`**: mudar de `Não confirmado` → **`Confirmado`** (`models.md`; Remote Agents usam cota do plano e **Remote Control fica bloqueado** com BYOK).
2. **`api-oauth`**: mudar de `Não confirmado` → **`Confirmado`** (`faq.md` + `/terms`; proibido exportar OAuth para terceiros ou raw proxy; **permitido** `agy -p` headless e `agy acp`; Google AI Ultra tem fluxo oficial separado).
3. **`web-referencias`**: mudar de `Não confirmado` → **`Confirmado (Nativo)`** (`read_file` com `VideoOptions` para `.mp4/.webm` e clamping corrigido no `agy 1.6.4`).
4. **`gpu-colab-mcp` / `gpu-colab-cli`**: atualizar com plugin oficial **`agy plugin install https://github.com/googlecolab/google-colab-cli`** (`PR #337`, `google-colab 1.0`) + `google-colab-cli 0.8.1` (`colab run` efêmero com auto-teardown).
5. **`hrn-skills-sob-demanda`**: atualizar para **Discovery Manifests** nativos (`.agents/skills.json` com `inherits`/`include_only` em `customization-discovery.md`), sem workaround em `GEMINI.md`.
6. **`ctx-ignore`**: registrar como **`Descartado / Inexistente na doc oficial`** (`0` ocorrências em `antigravity.google`).

## 5. Decisões Técnicas Não Óbvias (Constraints a Preservar)
- **Schema `model:` em `agents/*/agent.md`:** aceita apenas `inherit | flash | pro` (IDs específicos como `gemini-helium-high` pertencem a `settings.json` / `--model`).
- **Nomes legados em `tools:` do Core:** **NÃO migrar** — smoke test em `agy 1.6.4` provou `legacy view_file` sem hang (`6.68s` / `10.101 tok`) vs `modern read_file` (`8.27s` / `10.486 tok`).
- **Camada 2 E2E (`agy-cli`):** `--max-cost 0.50` aciona `PROVIDER_NO_COST_GUARANTEE` em `fail_closed` (honestidade metodológica: `INCOMPLETE — NOT_VALIDATED`).
- **WSL2 headless + Colab:** `colab-cli` exige backend de keyring (`--with keyrings.alt`) quando não há `gnome-keyring`/ADC.

## 6. Arquivos e Evidências-Chave
- `docs/OPERATIONAL-GUIDE.md`
- `PARITY-MATRIX.md`
- `04-backlog-evolucao.md` (Fase F — Onda 6)
- `reports/radar/decisions.json` (`ONDA-6-CONSOLIDADA`)
- `reports/wave6-helium-subagents-det/{report.md,manifest.json,agy-1.6.4-tools-smoke.json}`
- `reports/wave6-helium-subagents-e2e/probe-e2e-20261224T054923Z-542ee3ea/report.md`
- `~/projects/antigravity-harness-enhancements/proposals/PROP-007-helium-subagents-orchestrator.md`

## 7. Pendências & Próximas Ações Humanas
- Abrir/aprovar PRs de promoção das branches de feature para `main`:
  - `clearer-engineering-harness`: `feat/onda-6-core-evolution -> dev -> staging -> main` (tag `v2.4.0`).
  - `antigravity-harness-enhancements`: `feat/onda-6-prop-007-helium-subagents -> dev -> main`.
  - `benchmark-antigravity`: `feat/onda-6-probe-helium-subagents -> dev -> main`.
  - `antigravity_world`: `feat/onda-6-p1-governance-and-validators -> main`.
- Opcional futuro: limpar os `14` `frontmatter_warnings` remanescentes em user skills externas (`~/.gemini/config/skills/`).
- Opcional futuro: rodar benchmark estatístico E2E `H0 vs H_cand` (`runs=3`) quando houver provider com teto financeiro verificável ou execução explicitamente autorizada sem `--max-cost`.

## 8. Riscos e Gatilhos de Revisão
- **Gatilho `W6-HELIUM-SUBAGENTS`:** revisar quando `agy` alterar schema de `agent.md` (`model:`, `tools:`, `commandExecutionPolicy:`) ou quando houver nova geração da família `gemini-helium-*`.
- **Gatilho Colab:** desabilitar sob demanda (`agy plugin disable google-colab`) se o bloco `customizations_block` se aproximar do teto (`20.000 tok`; hoje está em `2.104 tok`).

## 9. JSON Determinístico de Paridade (`65/65` IDs — `catalogo.json`)

```json
{
  "schema": "antigravity-world-parity-sync/v1",
  "generated_at": "2026-12-24",
  "onda": "Onda 6",
  "core_version": "2.4.0",
  "agy_version": "1.6.4",
  "items": [
    {"id": "ctx-indicador", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Checklist manual Desktop App"},
    {"id": "ctx-orcamentos", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "drift-check.sh [9/9]: rules 1591/20k, customizations 2104/20k"},
    {"id": "ctx-compactar", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "ajustado", "nota": "Documentado em docs/OPERATIONAL-GUIDE.md (/compact <foco>)"},
    {"id": "ctx-cache", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "nao_confirmado", "nota": "Principio KV-cache documentado no dossie 21/12 (0 codigo)"},
    {"id": "ctx-cli-uso", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Documentado em docs/OPERATIONAL-GUIDE.md (/context, /usage)"},
    {"id": "ctx-ignore", "hub": "descartado", "curadoria": "descartar", "conferencia": "nao_oficial", "nota": "0 ocorrencias em antigravity.google; usar .gitignore"},
    {"id": "hrn-gemini-md", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "GEMINI.md higienizado na Onda 6 (backup salvo; rules_block -636 B)"},
    {"id": "hrn-por-repo", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "6 skills duplicadas removidas (user_skills 22 -> 16, customizations -2148 B)"},
    {"id": "hrn-skills-sob-demanda", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Padrao nativo .agents/skills.json (inherits/include_only) documentado em OPERATIONAL-GUIDE.md"},
    {"id": "hrn-regras-trigger", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Validacao de trigger oficial adicionada ao drift-check.sh [7/9]"},
    {"id": "hrn-skillport", "hub": "descartado", "curadoria": "parcial", "conferencia": "confirmado", "nota": "Transpilador descartado (YAGNI); validador de schema absorvido no drift-check.sh"},
    {"id": "hrn-validar-skills", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "graphify (21/12) + clearer-bugfix e learned-lesson (Core v2.4.0, 0 warnings no Core)"},
    {"id": "hrn-drift-check", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "drift-check.sh estendido com validacao YAML + eager_servers + 4 testes (24/24 OK)"},
    {"id": "mod-por-tarefa", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Matriz Tarefa x Modelo x Esforco em OPERATIONAL-GUIDE.md + orchestrator_settings OK no agy 1.6.4"},
    {"id": "mod-helium", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "PROP-007 PARTIAL_COMPOSE + Core v2.4.0 (flash/pro/inherit + sandbox; tools: mantidos)"},
    {"id": "mod-raciocinio", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Matriz de esforco Low/Medium/High/Extra em OPERATIONAL-GUIDE.md"},
    {"id": "mod-cota-claude", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "ajustado", "nota": "Depende do plano; ModStage descartado"},
    {"id": "api-sem-chave-desktop", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Politica BYOK formalizada em docs/OPERATIONAL-GUIDE.md"},
    {"id": "api-cli", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "agy --settings com gemini.env (0600) documentado em OPERATIONAL-GUIDE.md"},
    {"id": "api-remotos", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Confirmado em models.md: Remote Agents usam plano e Remote Control fica bloqueado com BYOK"},
    {"id": "api-alerta-gasto", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Budget alert GCP obrigatorio antes de chave paga (OPERATIONAL-GUIDE.md)"},
    {"id": "api-overages", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Decisao de conta no plano"},
    {"id": "api-oauth", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Confirmado em faq.md + /terms; agy -p e agy acp permitidos; OAuth de terceiros proibido"},
    {"id": "api-creditos-plano", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Recurso nativo do plano Google AI Pro/Ultra"},
    {"id": "hab-arroba", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Documentado em docs/OPERATIONAL-GUIDE.md"},
    {"id": "hab-testes", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Testes direcionados (--filter/--bail) + rtk + Pre-Push CI Gate"},
    {"id": "hab-btw", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Documentado em docs/OPERATIONAL-GUIDE.md"},
    {"id": "hab-desfazer", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "agy 1.6.4 isolou /fork de /swarm (PARITY-MATRIX.md)"},
    {"id": "hab-nova-conversa", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Ctrl+L / nova conversa documentado em OPERATIONAL-GUIDE.md"},
    {"id": "hab-subagentes", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "6 subagentes CEH v2.4.0 + /swarm + run_workflow"},
    {"id": "hab-mcp-eager", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Auditado em drift-check.sh; eager_servers = [] no host"},
    {"id": "web-spec-7-partes", "hub": "nao_absorvido", "curadoria": "reaproveitar", "conferencia": "confirmado", "nota": "Ja existe em nando-design-studio; conectar por repo via .agents/skills.json"},
    {"id": "web-referencias", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Nativo via read_file (VideoOptions); clamping corrigido no agy 1.6.4"},
    {"id": "web-por-secao", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Pratica de prompting iterativo"},
    {"id": "web-vocabulario", "hub": "nao_absorvido", "curadoria": "reaproveitar", "conferencia": "confirmado", "nota": "Ja existe em nando-design-studio/motion.md"},
    {"id": "web-stack-3d", "hub": "descartado", "curadoria": "descartar", "conferencia": "nao_confirmado", "nota": "YAGNI no Core; coberto por skills demolab quando necessario"},
    {"id": "web-ai-studio", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "nao_confirmado", "nota": "Recurso externo ao Harness"},
    {"id": "web-publicar", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Cloud Run / estatico com creditos do plano"},
    {"id": "web-ai-studio-agentes", "hub": "descartado", "curadoria": "descartar", "conferencia": "nao_confirmado", "nota": "Fora do escopo do Harness"},
    {"id": "img-antigravity-nativo", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Subagente nativo image-generator ativo"},
    {"id": "img-uma-original", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Tecnica de consistencia visual"},
    {"id": "img-estruturas-nb", "hub": "nao_absorvido", "curadoria": "opcional", "conferencia": "confirmado", "nota": "Apenas em references/ de skill de midia se necessario (0 B em always_on)"},
    {"id": "img-nb3", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Skill demolab:nano-banana-parallax ativa; acompanhar NB3 no tool nativo"},
    {"id": "img-higgsfield", "hub": "descartado", "curadoria": "descartar", "conferencia": "ajustado", "nota": "Custo extra / patrocinio / redundante com gemini-omni-flash-api"},
    {"id": "img-flow", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Creditos do plano Google AI"},
    {"id": "img-audio-agente", "hub": "descartado", "curadoria": "descartar", "conferencia": "nao_confirmado", "nota": "Coberto pelo plugin gemini-api e skill media-use ja instalados"},
    {"id": "img-hyperframes", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "6 skills instaladas em fonte unica ~/.agents/skills/ (duplicatas removidas)"},
    {"id": "gpu-colab-mcp", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Plugin oficial google-colab 1.0 instalado e homologado (PR #337, sem eager)"},
    {"id": "gpu-colab-cli", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "google-colab-cli 0.8.1 (--with keyrings.alt) homologado; colab run OK"},
    {"id": "gpu-erro-503", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "nao_confirmado", "nota": "Troubleshooting opcional para GPU"},
    {"id": "gpu-unidades", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "colab usage validado: 600.75 compute units"},
    {"id": "gpu-desligar", "hub": "absorvido", "curadoria": "manter", "conferencia": "confirmado", "nota": "Resolvido com colab run efemero + colab sessions (0 VMs orfas)"},
    {"id": "gpu-privacidade", "hub": "descartado", "curadoria": "descartar", "conferencia": "ajustado", "nota": "Risco/premissa fragil; processar dados sensiveis localmente"},
    {"id": "gpu-3d", "hub": "descartado", "curadoria": "descartar", "conferencia": "ajustado", "nota": "YAGNI / nicho 3D"},
    {"id": "age-gemini-agente", "hub": "monitorar_radar", "curadoria": "monitorar", "conferencia": "ajustado", "nota": "Indisponivel no BR; Antigravity ja possui /schedule + automation"},
    {"id": "age-config", "hub": "descartado", "curadoria": "descartar", "conferencia": "nao_confirmado", "nota": "Conflita com menor privilegio CEH"},
    {"id": "age-memoria", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "nao_confirmado", "nota": "Equivalente local: GEMINI.md + dev-memory"},
    {"id": "age-mcp-custom", "hub": "monitorar_radar", "curadoria": "monitorar", "conferencia": "ajustado", "nota": "Restrito a EUA/ingles; futuro conector dev-memory"},
    {"id": "age-zapier", "hub": "descartado", "curadoria": "descartar", "conferencia": "nao_confirmado", "nota": "Patrocinio nos videos / YAGNI / indisponivel no BR"},
    {"id": "pes-fora-da-conversa", "hub": "absorvido", "curadoria": "manter", "conferencia": "ajustado", "nota": "firecrawl + subagente research + reports/radar/*.md + context-mode"},
    {"id": "pes-sites", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "confirmado", "nota": "Recurso nativo do Gemini Notebook"},
    {"id": "pes-comics", "hub": "descartado", "curadoria": "descartar", "conferencia": "confirmado", "nota": "Fora do escopo do Harness"},
    {"id": "pes-audio-imersivo", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "ajustado", "nota": "Recurso nativo do Gemini Notebook (beta)"},
    {"id": "pes-gerar-depois", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "ajustado", "nota": "Recurso nativo do Gemini Notebook"},
    {"id": "pes-fontes-dinamicas", "hub": "nativo_guia", "curadoria": "manter", "conferencia": "nao_confirmado", "nota": "Desligar em pesquisas Google-First para evitar ruido"}
  ]
}
```

## 10. Aprovação & Checklist de Transferência
- [x] Todos os 65 IDs de `analise-indice-duet-65-achados.md` presentes no JSON acima (zero omissões, zero duplicatas).
- [x] Nenhum segredo/token incluído no documento.
- [ ] **Ação do usuário:** revisar este Handoff e colar o JSON da Seção 9 + correções da Seção 4 no agente Duet para atualizar `antigravity-hub/catalogo.json`.
