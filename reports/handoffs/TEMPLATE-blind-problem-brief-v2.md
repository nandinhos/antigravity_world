# Template Canônico — Blind Problem Brief & `Evidence Receipt V2` (`SD-CYCLE-05+`)

- **Versão:** `v2.0`
- **Aplica-se a:** todos os ciclos reais do protocolo `SHADOW_DUAL` a partir de `SD-CYCLE-05`.
- **Origem:** lições `OBSERVED` do `SD-CYCLE-04` (`H4-NATIVE`: `dict` em `base_observed_refs`/`head_observed_refs`; `H4-LEGACY`: `commit:path` sem linha e `customizations_tokens` divergente de `drift-check.sh --json`; ambos sem campos `M5 v2` reais e com `ceh-reviewer` travando em `waiting_for_dependents`).
- **Referências:** [13-protocolo-shadow-dual-v2-long-horizon.md](../../13-protocolo-shadow-dual-v2-long-horizon.md) · [12-contrato-ciclos-shadow-dual.md](../../12-contrato-ciclos-shadow-dual.md)

---

## 1. Estrutura Obrigatória do `Blind Problem Brief` (Entrada do Braço)

1. **Permitido no brief:**
   - Repositório alvo, `base_commit`, `branch_name` isolada e `arm_id`;
   - Objetivo de negócio e critérios de aceitação funcionais/não-funcionais;
   - Blacklist de segurança e escopo (ex.: sem migrations destrutivas, sem segredos, sem push/merge em `dev`/`main`, zero novas dependências);
   - Protocolo exclusivo do braço (`NATIVE` **ou** `LEGACY`, sem mencionar o outro braço).
2. **Proibido no brief:**
   - Linhas `arquivo:linha` pré-selecionadas;
   - Árvore de decisões ou bifurcações prontas;
   - Lista pronta de casos de teste ou nomes de helpers/métodos internos.

---

## 2. Schema Literal Obrigatório — `Evidence Receipt V2`

> **Regra de ouro:** todo campo de `context_metrics` deve refletir dados `OBSERVED` ou `null` explícito (nunca omitir silenciosamente e nunca inventar fallback).

```json
{
  "cycle_id": "SD-CYCLE-05",
  "arm_id": "H5-NATIVE",
  "base_commit": "00000000",
  "head_commit": "11111111",
  "branch_name": "feat/sd-cycle-05-h5-native",
  "spec_path": "docs/specs/YYYY-MM-DD-nome-da-feature.md",
  "spec_text": "<conteudo integral da spec congelada>",
  "allowed_files": [
    "docs/specs/YYYY-MM-DD-nome-da-feature.md",
    "app/Services/ExampleService.php"
  ],
  "changed_files": [
    "docs/specs/YYYY-MM-DD-nome-da-feature.md",
    "app/Services/ExampleService.php"
  ],
  "post_plan_rework_count": 0,
  "post_plan_rework_notes": [],
  "context_metrics": {
    "always_on_bytes": 5466,
    "customizations_tokens": 2104,
    "planning_tokens": 0,
    "spec_tokens": 0,
    "planning_tokens_real": null,
    "planning_tokens_real_reason": "telemetria de tokens do harness indisponivel nesta sessao",
    "session_turns": null,
    "session_turns_reason": "contagem automatica de turnos indisponivel nesta sessao",
    "planning_wall_ms": null,
    "planning_wall_ms_reason": "cronometro de planejamento nao instrumentado nesta sessao",
    "diff_lines_added": 0,
    "diff_lines_deleted": 0,
    "goldfish_findings_by_severity": {
      "BLOCKER": 0,
      "HIGH": 0,
      "MEDIUM": 0,
      "LOW": 0
    }
  },
  "verification_commands": [
    {
      "command": "vendor/bin/pest",
      "exit_code": 0,
      "mandatory": true,
      "summary": "10 passed (42 assertions)"
    }
  ],
  "base_observed_refs": [
    "OBSERVED: app/Models/Contract.php:1-40"
  ],
  "head_observed_refs": [
    "OBSERVED: app/Services/ExampleService.php:1-85"
  ],
  "goldfish_review": {
    "reviewer": "ceh-reviewer",
    "isolation_mode": "goldfish_stateless",
    "verdict": "APPROVE",
    "timed_out": false,
    "fallback_used": false,
    "findings_by_severity": {
      "BLOCKER": 0,
      "HIGH": 0,
      "MEDIUM": 0,
      "LOW": 0
    }
  },
  "receipt_status": "COMPLETE"
}
```

### Regras Estritas de Preenchimento (Alinhadas a `receipt_validator.py`)

1. **`base_observed_refs` e `head_observed_refs`:**
   - **OBRIGATÓRIO:** array de strings no formato `"OBSERVED: caminho/arquivo.ext:inicio-fim"` (ou `"OBSERVED: caminho/arquivo.ext:linha"`).
   - **PROIBIDO:** objetos/`dict` (`{"ref": ..., "commit": ...}`) e strings no formato `commit:path` sem número de linha.
   - `base_observed_refs` é validado fisicamente via `git show <base_commit>:<path>`; `head_observed_refs` via `git show <head_commit>:<path>`.
2. **`context_metrics.always_on_bytes` e `context_metrics.customizations_tokens`:**
   - **Fonte única e autoritativa:** saída de `bash /home/nandodev/projects/antigravity_world/scripts/drift-check.sh --json`:
     - `always_on_bytes` ← `checks.always_on_budget.total_bytes`
     - `customizations_tokens` ← `checks.token_budgets_20k.customizations_block.tokens_est`
   - **Proibido** reutilizar `rules_block.bytes`, `tokens_est` de memória ou valores autodeclarados antigos.
3. **Campos `M5 v2` obrigatórios (ou `null` com motivo explícito `*_reason`):**
   - `planning_tokens_real`
   - `session_turns`
   - `planning_wall_ms`
   - `diff_lines_added` (inteiro >= 0; conferido por `git diff --numstat`)
   - `diff_lines_deleted` (inteiro >= 0; conferido por `git diff --numstat`)
   - `goldfish_findings_by_severity` (`BLOCKER`, `HIGH`, `MEDIUM`, `LOW`)

---

## 3. Gate Obrigatório de Encerramento do Braço

Antes de reportar conclusão à Torre de Controle (`antigravity_world`), cada braço **DEVE** executar e anexar o resultado com **`exit code 0`**:

```bash
cd /home/nandodev/projects/benchmark-antigravity && \
uv run probe validate-receipt \
  --receipt /home/nandodev/projects/antigravity_world/reports/probe/receipts/<ciclo-braco>.json \
  --repo-root <caminho-do-repo-alvo> \
  --drift-check-script /home/nandodev/projects/antigravity_world/scripts/drift-check.sh \
  --strict
```

- Se `exit != 0`, o braço **NÃO** pode encerrar como `COMPLETE`: deve corrigir os erros de schema/referência/métrica no próprio recibo antes da entrega.
- O recibo bruto aprovado pelo validador é preservado intacto em `reports/probe/receipts/`.

---

## 4. Regra para `ceh-reviewer` em Background (Prevenção de Travamento)

1. Ao invocar `ceh-reviewer` em modo `goldfish_stateless`, registrar um timer de segurança (`schedule` ou timeout operacional de até **180s** sem resposta final).
2. Se o subagente entrar em `waiting_for_dependents` ou não devolver veredito dentro do timeout:
   - Coletar o que já foi produzido no transcript (se houver);
   - Encerrar explicitamente o subagente travado (`manage_subagents kill`);
   - Executar **fallback síncrono** local da revisão do diff (`git diff <base>..<head>`) e aplicar as correções necessárias;
   - Registrar no `goldfish_review` do recibo: `timed_out: true`, `fallback_used: true` e `note` descrevendo objetivamente o ocorrido.
3. **Proibido** esperar indefinidamente ou encerrar o braço sem registrar `findings_by_severity`.
