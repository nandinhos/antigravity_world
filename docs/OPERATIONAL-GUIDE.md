# Guia Operacional — BYOK, Compliance OAuth, Modelos e Contexto (`agy 1.6.4`)

- **Escopo:** Referência operacional sob demanda (`0 B` em `always_on`)
- **Versão CLI de Referência:** `agy 1.6.4` (`OBSERVED` em `2026-12-24`)
- **Fontes Primárias:** `antigravity.google/docs/{models,gemini-api,faq,context-and-tokens,customization-discovery,subagents}.md` e `/terms`

---

## 1. Política BYOK (Bring Your Own Key)

1. **Desktop App:** manter o campo de chave de API **vazio** no uso cotidiano (preserva cota e telemetria do plano).
2. **CLI em contingência:** usar somente via flag isolada com segredo em arquivo protegido (`chmod 0600`):
   ```bash
   (umask 077 && mkdir -p ~/.config/antigravity && chmod 0600 ~/.config/antigravity/gemini.env)
   source ~/.config/antigravity/gemini.env
   agy --settings '{"modelProvider":"gemini"}'
   ```
3. **Limitações oficiais:**
   - **Remote Agents** consomem a cota do plano (não usam chave BYOK).
   - **Remote Control** fica **bloqueado** quando BYOK está ativo.
4. **Controle de custo:** configurar **budget alert** no GCP Billing antes de ativar qualquer chave paga.

---

## 2. Compliance OAuth

- **Proibido:** exportar/reaproveitar tokens OAuth do Antigravity em ferramentas de terceiros ou expor o cliente como *raw model proxy*.
- **Permitido:** execução headless oficial via `agy -p` e integração padronizada via `agy acp`.
- **Planos parceiros:** assinaturas Google AI Ultra possuem fluxo oficial próprio e separado em aplicativos parceiros.

---

## 3. Matriz *Tarefa × Modelo × Esforço*

| Tipo de Tarefa | Modelo / Perfil Recomendado | Esforço | Observação |
| :--- | :--- | :--- | :--- |
| Arquitetura, SDD, decisões críticas | `Orchestrator` (`Neon` planner) ou `Carbon` | `High` | Planejamento antes de delegar |
| Execução multi-arquivo / subagentes rápidos | `Gemini Helium` | `Medium` / `High` | Menos releituras e saída mais enxuta |
| Auditoria adversarial / revisão de risco `HIGH` | `Neon` / `Carbon` / `pro` | `High` | Operar com contexto mínimo (Goldfish) |
| Tarefas triviais, buscas rápidas | `flash` / `Helium` | `Low` | Menor latência e custo |

> **Schema oficial de subagentes (`agents/*/agent.md`):** o campo `model` aceita **apenas** `inherit`, `flash` ou `pro`. IDs específicos de modelo (`orchestrator.planner` / `orchestrator.executor`) pertencem ao `settings.json` (corrigido no `agy 1.6.4`) ou à flag `--model` do CLI.

---

## 4. Composição de Skills por Repositório (`.agents/skills.json`)

Para conectar acervos de skills específicos (como `nando-design-studio`) apenas em projetos web/UI sem inflar o escopo global, utilize **Discovery Manifests** nativos (`customization-discovery.md`):

```json
{
  "inherits": ["~/.agents/skills"],
  "include_only": [
    "nando-design-studio/ui-review",
    "tailwindcss-development"
  ]
}
```

---

## 5. Hábitos Nativos de Economia de Contexto

- Use `@arquivo` para injetar apenas o contexto necessário em vez de colar arquivos inteiros.
- Use `Ctrl+L` ao trocar de assunto não relacionado.
- Use `/compact <foco>` para compactar conversas longas preservando o objetivo atual.
- Use `/btw` para perguntas paralelas rápidas sem poluir a linha principal.
- Use `/rewind` e `/fork` para explorar alternativas (no `agy 1.6.4`, `/fork` é isolado de `/swarm`).
- Monitore consumo com `/context` e `/usage`.
- Execute testes direcionados (`--filter`, `--bail`, `pytest -k`) durante iterações intermediárias.
- Para análise de vídeo local, prefira leitura nativa via `read_file` com `VideoOptions` (clamping de áudio/vídeo corrigido no `agy 1.6.4`).

---

## 6. Google Colab Sob Demanda (CLI + Plugin Oficial)

- **Versões homologadas (`OBSERVED`, `2026-12-24`):** `google-colab-cli 0.8.1` (com `--with keyrings.alt` no WSL2 headless) e plugin `google-colab 1.0` (`1 skill`, `1 MCP server`, sem `eager: true`).
- **Orçamento:** `+0 B` em `always_on`; `customizations_block = 2.104 / 20.000 tok` (mantido habilitado).
- **Toggle opcional:** `agy plugin disable google-colab` / `agy plugin enable google-colab`.
- **Execução segura:** preferir `colab run <script.py>` (VM efêmera com auto-teardown) e validar `colab sessions` ao final (`0` sessões ativas).

