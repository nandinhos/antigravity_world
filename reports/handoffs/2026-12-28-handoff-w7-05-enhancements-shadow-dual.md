# HANDOFF — W7-05 Transição `ACTIVE_3P → SHADOW_DUAL` em `EXPERIENCE.md` — 2026-12-28

**Destinatário:** Agente de Execução no workspace `/home/nandodev/projects/antigravity-harness-enhancements`
**Gerado por:** Antigravity (`antigravity_world` — Sessão Onda 7 `feat/onda-7-shadow-dual-cycles`)
**Projeto:** `antigravity-harness-enhancements` (Camada 3rd-Party / `EXPERIENCE.md`)
**Contrato Pai:** [12-contrato-ciclos-shadow-dual.md](../../12-contrato-ciclos-shadow-dual.md)

---

## 1. Estado
- **Pré-condições obrigatórias para iniciar esta sessão:**
  1. `4/4` PRs da Onda 7 (`world#8`, `core#50`, `enhancements#19`, `benchmark#13`) `MERGED` no GitHub;
  2. Core atualizado (`v2.5.0` / `W7-02 @ e0e3b59`) já instalado no runtime local pelo Operador Humano via `./install.sh` em `clearer-engineering-harness` com `drift-check.sh PASS 9/9` (`5.466 / 22.000 B`).
- **Estado esperado de `antigravity-harness-enhancements`:** branch `dev` sincronizada (`51872e6` — merge do PR #19).

---

## 2. Tarefa
Derivar a branch `docs/onda-7-w7-grill-shadow-dual` a partir de `dev` e atualizar **exclusivamente** `EXPERIENCE.md`:
1. Na **Matriz Resumo** e na entrada **`W7-GRILL-01`**:
   - Atualizar o status de `W7-GRILL-01` de `PROPOSTO (PILOTO)` para `SHADOW_DUAL (EM COLETA 0/3)`.
   - Registrar os hashes/PRs auditados da Onda 7 (`core#50 MERGED @ e0e3b59`, `enhancements#19 MERGED @ 5bc31db`, `benchmark#13 MERGED`).
2. Na tabela **Rastreamento Granular `ADR-004`** dentro de `W7-GRILL-01`:
   - Atualizar a coluna `Estado ADR-004` das 4 ferramentas (`brainstorming`, `scope-guard`, `bc-plan`, `ddd-deep-domain`) de `ACTIVE_3P` para `SHADOW_DUAL`.
   - Atualizar `Probe M1–M6` de `PENDENTE W7-04` para `AVALIADOR PRONTO (AGUARDANDO CAMPANHA CONTROLLED_AB)` e manter `Ciclos Reais` em `0 / >= 3` até a execução dos ciclos `SD-CYCLE-01..03`.
3. Manter **todas as 4 skills externas 100% ativas em paralelo** durante a coleta `SHADOW_DUAL`.

---

## 3. Constraints Obrigatórios
- **Confinamento de Workspace:** editar apenas arquivos dentro de `/home/nandodev/projects/antigravity-harness-enhancements`.
- **Orçamento `always_on`:** `+0 B` (`rules/guardrails-safety.md` intacto em `988 B`).
- **Preservação 3rd-Party (`ADR-004`):** não desabilitar, mover ou remover nenhuma das 4 skills externas (`brainstorming`, `scope-guard`, `bc-plan`, `ddd-deep-domain`).
- **Padrão de commits:** Português do Brasil, `<prefixo> (<escopo>): <descrição <= 72 chars>` + bullets; sem emojis, sem `Co-Authored-By` nem rodapés de IA.
- **Governança:** nunca fazer merge de PR nem push direto em `main`/`dev`.

---

## 4. Enums e Contratos Válidos (`ADR-004`)
- Estados válidos de ciclo de vida 3rd-party: `ACTIVE_3P | SHADOW_DUAL | RETIRED_BY_NATIVE`
- Ferramentas rastreadas: `"brainstorming" | "scope-guard" | "bc-plan" | "ddd-deep-domain"`
- Vereditos do Probe: `"ELIGIBLE_FOR_SHADOW_TO_RETIRE" | "HOLD_SHADOW_DUAL" | "KEEP_ACTIVE_3P"`

---

## 5. Arquivos Permitidos (Whitelist)
- `EXPERIENCE.md` (editar)

---

## 6. Arquivos Proibidos (Blacklist)
- `rules/guardrails-safety.md` (manter `988 B`)
- `hooks/*` e `bootstrap-workstation.sh`
- `proposals/PROP-008-clearer-grill-decisions-and-research.md` e `skills/ceh-research-bridge/SKILL.md`
- Diretório de certificados protegido pela política `G9/AL1`
- Qualquer arquivo fora de `/home/nandodev/projects/antigravity-harness-enhancements`

---

## 7. Critério de DONE
- [ ] Branch `docs/onda-7-w7-grill-shadow-dual` criada a partir de `dev`
- [ ] `EXPERIENCE.md` atualizado com `W7-GRILL-01` em `SHADOW_DUAL (EM COLETA 0/3)` e as 4 ferramentas em `SHADOW_DUAL`
- [ ] `uv run pytest -q` → `exit 0`
- [ ] `bash /home/nandodev/projects/antigravity_world/scripts/drift-check.sh` → `PASS 9/9` (`always_on = 5.466 / 22.000 B`)
- [ ] Commit limpo em pt-BR e working tree vazio

---

## 8. Decisões Já Tomadas (NÃO Redecidir)
1. Todas as 4 ferramentas entram em `SHADOW_DUAL` operando em paralelo com `clearer-grill`.
2. A eventual aposentadoria futura será individual por ferramenta (`ADR-004 §2`), com ressalva preservada para `bc-plan` em fluxos `PHASES.md`/`ralph-control` enquanto `CAND-LOOP-01` estiver aberto.

---

## 9. Anti-Patterns a Evitar
- Não remover ou mover links das 4 skills externas em `~/.agents/skills/` ou `~/.gemini/config/skills/` durante esta transição.
- Não registrar métricas `M1–M6` simuladas como se fossem campanha `CONTROLLED_AB` real.

---

## 10. Próximos Passos
1. Validar pré-condições (`git pull --ff-only origin dev` e `drift-check.sh PASS 9/9`).
2. Criar `docs/onda-7-w7-grill-shadow-dual` e editar `EXPERIENCE.md`.
3. Rodar `uv run pytest -q` e `drift-check.sh`.
4. Commitar em pt-BR e liberar execução dos ciclos `SD-CYCLE-01..03`.
