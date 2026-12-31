# <img src="./docs/img/Antigravity-World.svg" width="36" height="36" alt="Antigravity World" align="absmiddle" /> Antigravity World

> **Idioma / Language:** 🇧🇷 **Português (BR)** | [🇺🇸 English](./README.md)

**Hub central de governança, arquitetura, pesquisa oficial e evolução contínua do ecossistema Antigravity Harness.**

![Backlog](https://img.shields.io/badge/Backlog-Ondas%201--8%20%C2%B7%20Core%20v2.5.0-10B981?style=flat-square)
![Drift Check](https://img.shields.io/badge/Drift%20Check-9%2F9%20PASS-0EA5E9?style=flat-square)
![CI](https://img.shields.io/badge/GitHub%20Actions-3%2F3%20Repos%20de%20C%C3%B3digo%20Green-22C55E?style=flat-square)
![Context Budget](https://img.shields.io/badge/always__on-5.787%20B%20%2F%2022%20KB-6366F1?style=flat-square)

---

## 1. Estrutura do Ecossistema

O ecossistema é dividido em **camadas independentes por repositório**, garantindo que o núcleo de segurança funcione de forma autônoma enquanto extensões, benchmarks e governança evoluem sem acoplamento frágil.

![Estrutura do Ecossistema Antigravity](./assets/pt-br/architecture-ecosystem-pt.jpg)

| Repositório | Papel | Branch Ativa | Contrato / Responsabilidade |
| :--- | :--- | :--- | :--- |
| [**`antigravity_world`**](https://github.com/nandinhos/antigravity_world) | **Governança & Radar** | `main` | ADRs, matriz de paridade, fontes oficiais e `drift-check.sh` |
| [**`antigravity-clearer-engineering-harness`**](https://github.com/nandinhos/antigravity-clearer-engineering-harness) | **Core ($H_0$ / Compose)** | `main` (`v2.5.0`) / `dev` | Núcleo autônomo: Safety Gate, `SessionStart` snapshot, filtro Head-Tail, `ceh-bench`, `ceh_core.api v1.0`, rules e testes (`87/87` suítes) |
| [**`antigravity-harness-enhancements`**](https://github.com/nandinhos/antigravity-harness-enhancements) | **3rd-Party (*Propose*)** | `main` *(código)* / `dev-security-opt-01-p01` *(telemetria)* | `hooks_dispatcher.py`, economia de tokens (RTK, `context-mode` v2), `EXPERIENCE.md` |
| **`benchmark-antigravity`** *(privado)* | **Probe (Evals & A/B)** | `main` *(release)* / `dev` | `uv run probe compare`, `probe parity` e isolamento em HOME virtualizado |

---

## 2. Pipeline *Propose → Probe → Compose → Memory*

Toda mudança nasce de uma hipótese mensurável, é contrastada contra o baseline ($H_0$) em ambiente isolado e tem seu desfecho registrado para evitar *over-scaffolding* quando os modelos evoluem.

![Pipeline Propose Probe Compose Memory](./assets/pt-br/pipeline-propose-probe-compose-pt.jpg)

| Etapa | Dono | Entrada | Saída / Critério de Aceite |
| :--- | :--- | :--- | :--- |
| **1. Propor (*Propose*)** | `enhancements` | Gargalos de telemetria ou *release notes* oficiais | Manifesto em `proposals/TEMPLATE.md` (hipótese + custo estimado) |
| **2. Validar (*Probe*)** | `benchmark` | Baseline ($H_0$) vs Candidato ($H_{cand}$) | `manifest.json` + `report.md` (`uv run probe compare` / `probe parity`) |
| **3. Compor (*Compose*)** | `Core` / `enhancements` | Ganho líquido comprovado sem regressão | Promoção ao Core ($H_0$) ou camada 3rd-party mantendo `always_on <= 22 KB` |
| **4. Memória (*Memory*)** | `enhancements` / `world` | Resultado aprovado ou rejeitado | Registro em `EXPERIENCE.md` com **gatilho de revisão por versão de modelo** |

---

## 3. Workflow `/swarm`, Quality Gates & CI

Execuções multi-repositório seguem o princípio **1 Repositório = 1 Dono**, com verificação independente somente leitura (`w-verifier`), certificação local pré-push (`test-runner.sh`) e esteiras gratuitas no GitHub Actions.

![Workflow Swarm e CI](./assets/pt-br/workflow-swarm-ci-pt.jpg)

### Comandos Rápidos de Auditoria

```bash
# Auditoria global somente leitura (repos, hooks, orçamento always_on, MCP e paridade CLI/IDE)
./scripts/drift-check.sh --json

# Comparação determinística A/B e paridade de superfícies (no repo benchmark-antigravity)
uv run probe compare --baseline ../antigravity-clearer-engineering-harness/clearer-engineering --candidate ../antigravity-clearer-engineering-harness/clearer-engineering
uv run probe parity
```

> Para ambientes customizados, defina `ANTIGRAVITY_PROJECTS_DIR` caso os repositórios não estejam em `$HOME/projects`.

---

## 4. Radar de Pesquisa Oficial (`Google-First`)

Como a plataforma Antigravity e os modelos Gemini estão em evolução contínua, **toda investigação e atualização normativa parte exclusivamente de fontes primárias oficiais** — priorizando a documentação oficial da Google, onde residem as especificações de hooks, plugins, MCP, sandbox e *release notes* (ELNs).

![Radar de Pesquisa Oficial Google-First](./assets/pt-br/research-radar-official-pt.jpg)

| Fonte Primária Oficial | O Que Monitorar | Link Direto |
| :--- | :--- | :--- |
| **Índice Mestre de Docs (LLM-ready)** | Mapa completo de páginas `.md` da plataforma | [antigravity.google/llms.txt](https://antigravity.google/llms.txt) |
| **Changelog & Release Notes** | Novidades por superfície (`App`, `CLI`, `IDE`, `SDK`, `Extensions`) | [antigravity.google/docs/changelog.md](https://antigravity.google/docs/changelog.md) |
| **Hooks, Plugins, Skills, Rules & Sandbox** | Contratos `PreToolUse`/`PostToolUse`, `always_on`, MCP e isolamento | [RESEARCH-SOURCES.md](./RESEARCH-SOURCES.md) |
| **Antigravity Python SDK** | Orquestração programática, *agent leasing* e ferramentas customizadas | [google-antigravity/antigravity-sdk-python](https://github.com/google-antigravity/antigravity-sdk-python) |
| **Google Gemini API & Modelos** | Capacidades nativas de modelos, Gemini Decisions API e *tool calling* | [ai.google.dev/gemini-api/docs](https://ai.google.dev/gemini-api/docs) |
| **Model Context Protocol (MCP)** | Especificação oficial de servidores e schemas de ferramentas | [modelcontextprotocol.io](https://modelcontextprotocol.io/) |

Guia operacional completo de pesquisa e monitoramento contínuo em **[RESEARCH-SOURCES.md](./RESEARCH-SOURCES.md)**.

---

## 5. Navegação Rápida da Documentação

| Categoria | Documento | Resumo |
| :--- | :--- | :--- |
| **Pesquisa Oficial** | [RESEARCH-SOURCES.md](./RESEARCH-SOURCES.md) · [English](./RESEARCH-SOURCES_EN.md) | Fontes primárias Google Antigravity, Gemini API, MCP e protocolo de radar contínuo |
| **Paridade de Superfícies** | [PARITY-MATRIX.md](./PARITY-MATRIX.md) | Matriz `CLI` / `IDE` / `APP Desktop 2.0` + checklist manual do Desktop 2.0 |
| **Guia Operacional** | [docs/OPERATIONAL-GUIDE.md](./docs/OPERATIONAL-GUIDE.md) | Política BYOK, compliance OAuth, matriz de modelos, `.agents/skills.json` e hábitos de contexto (`agy 1.6.4`) |
| **Arquitetura & Diagnóstico** | [01-mapa](./01-mapa-componentes-e-dependencias.md) · [02-riscos](./02-diagnostico-riscos-e-evals.md) · [03-arquitetura](./03-arquitetura-alvo-e-pipeline.md) | Mapeamento *Harness²*, diagnóstico de *drift* e pipeline alvo |
| **Backlog & Execução** | [04-backlog](./04-backlog-evolucao.md) · [05-onda1](./05-plano-cirurgico-swarm.md) · [06-onda2](./06-plano-cirurgico-onda2.md) · [07-onda3](./07-plano-cirurgico-onda3.md) · [08-alinhamento](./08-plano-alinhamento-harness.md) · [09-onda4](./09-plano-cirurgico-onda4.md) · [10-onda5](./10-plano-cirurgico-onda5.md) · [11-clearer-grill](./11-plano-integracao-clearer-grill.md) · [12-shadow-dual](./12-contrato-ciclos-shadow-dual.md) · [13-shadow-dual-v2](./13-protocolo-shadow-dual-v2-long-horizon.md) | Roadmap (Ondas 1–8, Core `v2.5.0`, `W7-05` `HOLD_SHADOW_DUAL`) e planos cirúrgicos |
| **Decisões (ADRs)** | [ADR-001](./ADRs/ADR-001-fronteira-evals-vs-benchmark.md) · [ADR-002](./ADRs/ADR-002-contrato-hooks-e-safety-gate.md) · [ADR-003](./ADRs/ADR-003-paridade-app-ide-cli.md) · [ADR-004](./ADRs/ADR-004-native-replacement-parity-gate.md) | Fronteira evals/benchmark, contrato Core ↔ 3rd-party, paridade APP/IDE/CLI e gate de substituição nativa |
| **Handoffs & Releases** | [reports/handoffs/](./reports/handoffs/) · [Onda 8 / `v2.5.0`](./reports/handoffs/2026-12-30-handoff-onda8-release-v2.5.0.md) · [Longitudinal](./reports/probe/longitudinal/report.md) | Handoffs multi-LLM e relatórios consolidados `SHADOW_DUAL` |
| **Automação** | [scripts/drift-check.sh](./scripts/drift-check.sh) | Verificação somente leitura `9/9` do ecossistema (saída humana e `--json`) |
| **Visualizador Interativo** | [studio/index.html](./studio/index.html) · [presets](./studio/projects/) | Simulação animada da Plataforma CEH / Fábrica de Software com dados trocáveis em JSON |
| **Dashboard Operacional CEH** | [dashboard/server.py](./dashboard/server.py) · [UI](./dashboard/index.html) | Painel em tempo real de features no Harness CEH (`python3 dashboard/server.py`) |
| **Radar Check (Read-Only)** | [scripts/radar-check.py](./scripts/radar-check.py) · [relatórios](./reports/radar/index.html) | Auditoria manual read-only Google-First com relatórios HTML datados em `reports/radar/` |

---

## 6. Habilitar Pré-Gate Gemini Decision 2 (Opt-In)

O pré-gate `gemini-decision-2` em [scripts/radar-check.py](./scripts/radar-check.py) é opcional (`--with-decision2`). Sem `GEMINI_API_KEY` no ambiente, ele retorna fallback seguro (`status: "SKIPPED"`).

**1. Definir a chave apenas na sessão atual (recomendado — não grava no histórico nem em disco):**

```bash
read -rs -p "Cole sua GEMINI_API_KEY: " GEMINI_API_KEY && export GEMINI_API_KEY && echo -e "\nOK (variavel definida na sessao)"
```

**2. Alternativa persistente fora do Git (`chmod 600`):**

```bash
(umask 077 && mkdir -p ~/.config/antigravity && touch ~/.config/antigravity/gemini.env && chmod 600 ~/.config/antigravity/gemini.env && read -rs -p "Cole sua GEMINI_API_KEY: " _k && printf 'export GEMINI_API_KEY=%q\n' "$_k" > ~/.config/antigravity/gemini.env && unset _k && echo -e "\nSalvo em ~/.config/antigravity/gemini.env (0600)")
```

Para carregar em uma nova sessão: `source ~/.config/antigravity/gemini.env`.

**3. Executar e inspecionar apenas o resultado do pré-gate:**

```bash
python3 scripts/radar-check.py --with-decision2 --no-html --json | python3 -c "import sys,json; print(json.dumps(json.load(sys.stdin)['decision2_pregate'], indent=2, ensure_ascii=False))"
```

- **Saídas válidas:** `noul` e `confidence` estritamente em `[0.0, 1.0]` (fora dessa faixa retorna `ERROR` com `items: []`).
- **Classificação (3 faixas):** `RELEVANT` (`noul >= 0.70`), `UNCERTAIN` (`confidence < 0.75`) e `LOW_PRIORITY` (caso contrário).
- **Segurança:** nunca cole chaves de API em chats, commits ou arquivos versionados.

---

## 7. Aliases Locais Padronizados (Opcional)

Para padronizar os atalhos de terminal do CEH e do pré-gate `gemini-decision-2`, adicione o bloco abaixo ao `~/.bashrc` (fora do bloco gerenciado pelo instalador do CEH):

```bash
cat <<'EOF' >> ~/.bashrc

# BEGIN ANTIGRAVITY LOCAL ALIASES
alias ceh-decide='python3 ~/.gemini/config/plugins/clearer-engineering/scripts/ceh_decisions.py'
alias ceh-branches='bash ~/.gemini/config/plugins/clearer-engineering/scripts/setup-branches.sh'
alias gemini-env='source ~/.config/antigravity/gemini.env'
alias radar-d2='source ~/.config/antigravity/gemini.env && python3 ~/projects/antigravity_world/scripts/radar-check.py --with-decision2'
# END ANTIGRAVITY LOCAL ALIASES
EOF
bash -n ~/.bashrc && source ~/.bashrc
```

| Alias | Finalidade |
| :--- | :--- |
| `ceh-decide` | Executa o motor System One (`ceh_decisions.py`). |
| `ceh-branches` | Executa o script de configuração de branches do CEH (`setup-branches.sh`). |
| `gemini-env` | Carrega `GEMINI_API_KEY` de `~/.config/antigravity/gemini.env` na sessão atual. |
| `radar-d2` | Carrega `gemini.env` e executa `radar-check.py --with-decision2` (aceita flags extras, ex.: `radar-d2 --no-html`). |

> **Nota (`v2.5.0`):** o alias `ceh-bench` (análise e comparação offline read-only de `transcript*.jsonl`) já é fornecido diretamente por `config/aliases.sh` do Core `clearer-engineering-harness` (recarga com `source ~/.bashrc` ou `source ~/.zshrc`).
