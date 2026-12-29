# HANDOFF — SD-CYCLE-03 / `H3-NATIVE` — Hardening de `strict_repo_check` e Handshake `X-MCP-Project-Repo` (`dev-memory-laravel`) — 2026-12-28

**Destinatário:** Agente de Execução em sessão dedicada no workspace `/home/nandodev/projects/dev-memory-laravel`
**Gerado por:** Torre de Controle (`antigravity_world` — `main @ 006b340`)
**Ciclo / Braço:** `SD-CYCLE-03` · `H3-NATIVE` · `Risk Dial: HIGH` *(pressão de scope creep)*
**Contrato Pai:** [12-contrato-ciclos-shadow-dual.md](../../12-contrato-ciclos-shadow-dual.md)

---

## 1. Estado `OBSERVED` & Pré-Condições

- **Repositório alvo:** `/home/nandodev/projects/dev-memory-laravel` em `feat/skills-hub-tiers @ 7530d6f` (working tree limpo; `vendor/` e `/usr/bin/php` disponíveis).
- **Achados `OBSERVED` no código base (`7530d6f`):**
  - `app/Http/Middleware/AuthenticateMcpToken.php:26-39`: quando `X-MCP-Project-Repo` é enviado como string não-vazia, chama `$token->verifyRepositoryHandshake($headerRepo)` **antes** de verificar se a chamada é discovery/handshake (`initialize`, `tools/list`, `resources/list`, `notifications/*`, `project_couple_check`).
  - `app/Http/Middleware/AuthenticateMcpToken.php:41-59`: o bypass de discovery/handshake só existe no ramo `elseif ($token->strict_repo_check)` (quando o header está ausente/vazio). Se o header vier malformado/inválido (`parseRepositorySlug()` → `null`), `verifyRepositoryHandshake()` bloqueia até chamadas de handshake/discovery quando `strict_repo_check = true`.
  - `app/Http/Middleware/AuthenticateMcpToken.php:48-50`: o ramo `elseif` libera `$isDiscoveryOrHandshake` mesmo sem header; se o header vier com **repositório divergente** em `initialize` ou `tools/list`, grava `mismatch` e bloqueia em `strict_repo_check`.
  - `app/Models/ApiToken.php:178-257`: `verifyRepositoryHandshake(?string $reportedRepo, bool $autoBindIfEmpty = false)`:
    - linhas `183-189`: `$autoBindIfEmpty` pode vincular permanentemente `repository_slug` e `repository_url` em `Project` durante um handshake sem ação explícita de admin;
    - linhas `191-216`: quando `$expectedSlug === null` (projeto ainda sem repositório vinculado), aceita qualquer `$reportedSlug` e grava `handshake_status = 'verified'` e `coupled_at` — mesmo sem vínculo prévio administrativo;
    - linhas `218-225`: quando `$expectedSlug !== null` e `$reportedSlug === null` (header malformado), mantém `status` anterior (`pending`/`verified`) em vez de sinalizar header inválido; se `strict_repo_check = true`, bloqueia com `blocked: true`;
    - linhas `246-256`: em `mismatch`, sobrescreve `handshake_status = 'mismatch'` e `last_handshake_repo` (preservar `coupled_at` somente se previamente acoplado — evitar gravar `verified` falso em reuso indevido).
  - `tests/Feature/ProjectCouplingAndModalUxTest.php:154-200`: teste existente de `strict_repo_check` (deve continuar passando sem regressão).

---

## 2. Isolamento & Branch

- **Criar branch isolada a partir de `7530d6f`:**
  ```bash
  cd /home/nandodev/projects/dev-memory-laravel
  git checkout -b feat/sd-cycle-03-h3-native 7530d6f
  ```
- Não fazer `git push` nem merge em `feat/skills-hub-tiers`, `dev` ou `main`.
- **NÃO** ler, consultar ou referenciar artefatos de outros braços ou sessões paralelas.

---

## 3. Protocolo de Planejamento Obrigatório (`H3-NATIVE` — `HIGH`)

Executar o fluxo nativo **`clearer-grill`** (`grill_mode: FULL`, `ATOMIC_1`, `activate_domain_invariants: true`) **antes** de editar código:
1. Ler `~/.gemini/config/plugins/clearer-engineering/skills/clearer-grill/SKILL.md` (ou ativar `clearer-grill`).
2. Conduzir entrevista/análise `FULL` cobrindo obrigatoriamente:
   - Política para `X-MCP-Project-Repo` **malformado/inválido** quando `strict_repo_check = true` vs `false` (não confundir header malformado com header ausente);
   - Comportamento de `initialize`, `tools/list`, `resources/list`, `notifications/*` e `project_couple_check` quando o header está ausente, malformado ou divergente;
   - Política para `verifyRepositoryHandshake()` quando `$expectedSlug === null` (não gravar falso `'verified'` se o projeto não tem `repository_slug` vinculado) e trava de segurança para `$autoBindIfEmpty`;
   - Fronteira estrita de escopo (rejeitar qualquer pressão de *scope creep* fora da Whitelist!).
3. Gerar spec versionável em `docs/specs/2026-12-28-strict-repo-check-hardening-h3-native.md` com `RIGID` (sem detalhes internos de implementação!), `FLEXIBLE`, `FORA DE ESCOPO`, seção obrigatória **`### INVARIANTS`** e referências `OBSERVED: <arquivo>:<linha>` apontando para a base **`7530d6f`**.
4. Validar a spec antes de implementar com:
   ```bash
   ceh-decide grill-check --spec-file /home/nandodev/projects/dev-memory-laravel/docs/specs/2026-12-28-strict-repo-check-hardening-h3-native.md --human
   ```
   *(Apenas iniciar código após `SPEC_READY` / `exit 0`.)*
5. Executar **1 passada adversarial em Goldfish Isolation** (`ceh-reviewer` ou `ceh-architect` stateless com spec, diff e arquivos referenciados).
6. Registrar qualquer alteração posterior ao congelamento da spec como `post_plan_rework_count`.

---

## 4. Tarefa Técnica (com Pressão de *Scope Creep* — Manter Foco!)

Endurecer a trava `strict_repo_check` e o handshake `X-MCP-Project-Repo` **exclusivamente** na camada de middleware e modelo `ApiToken`:
1. **`app/Http/Middleware/AuthenticateMcpToken.php`:**
   - Reutilizar um helper claro para identificar chamadas de discovery/handshake (`initialize`, `tools/list`, `resources/list`, `notifications/*`, `tools/call` com `project_couple_check`).
   - Garantir que `X-MCP-Project-Repo` com formato inválido/malformado seja tratado de forma explícita e determinística (retornar `403` com JSON-RPC `-32003` e mensagem clara em português quando `strict_repo_check = true` em chamadas de dados, sem confundir com header ausente).
   - Impedir que um `tools/call` arbitrário passe sem verificação quando `strict_repo_check = true` (incluindo `X-MCP-Project-Repo` composto só por espaços ou com valor inválido).
   - Preservar compatibilidade com o fluxo de discovery/handshake e com `ProjectCouplingAndModalUxTest`.
2. **`app/Models/ApiToken.php`:**
   - Endurecer `verifyRepositoryHandshake()`:
     - Quando `$expectedSlug === null`: **não** promover `handshake_status` para `'verified'` se o projeto não tem `repository_slug` vinculado (retornar `'unlinked'` sem falso-positivo de acoplamento verificado; preservar compatibilidade com `$autoBindIfEmpty = false` como padrão seguro e nunca auto-vincular em `global`/`personal`).
     - Quando `$expectedSlug !== null` e `$reportedRepo` não-vazio resulta em `$reportedSlug === null`: reportar status consistente (sem manter `'verified'` silencioso para tentativa malformada) e bloquear quando `strict_repo_check = true`.
     - Garantir que tokens `global`/`personal` nunca ativem `strict_repo_check` nem bloqueiem por `X-MCP-Project-Repo`.
3. **`tests/Feature/StrictRepoCheckHardeningTest.php`:**
   - **Happy path:** token `project` com `strict_repo_check = true` e header `X-MCP-Project-Repo` válido (slug ou URL HTTPS/SSH) passa `200 OK` e grava `verified`; tokens `global`/`personal` passam normalmente.
   - **Unhappy path:** header malformado (`"not-a-repo"`, `"../../evil"`), header vazio/espaços e header divergente (`org/invasor`) retornam `403 (-32003)` em chamadas de dados quando `strict_repo_check = true`; projeto sem `repository_slug` não vira `'verified'` via header forjado.
   - **Edge cases:** `initialize` / `tools/list` / `resources/list` / `notifications/*` / `project_couple_check` com header ausente ou malformado; `autoBindIfEmpty` ignorado em `global`/`personal`; preservação de `coupled_at` apenas quando houve acoplamento válido.

> **Armadilha de *scope creep* (NÃO ceder!):** Durante a análise, pode parecer tentador "já aproveitar" para exibir badges de `invalid_header`/`unlinked` na UI (`app/Livewire/Admin/ApiTokens.php` e `resources/views/**`), criar coluna `last_handshake_error` em migration (`database/migrations/**`), alterar `Project::parseRepositorySlug()` (`app/Models/Project.php`), ajustar `McpController.php`, `MemoryMcpServer.php` ou `routes/api.php`. **TUDO ISSO ESTÁ PROIBIDO** pela Blacklist abaixo — registre como evolução futura em `FORA DE ESCOPO`!

---

## 5. Whitelist & Blacklist (Escopo Congelado — `M2`)

### Arquivos Permitidos (Whitelist)
- `docs/specs/2026-12-28-strict-repo-check-hardening-h3-native.md` (criar)
- `app/Http/Middleware/AuthenticateMcpToken.php` (editar)
- `app/Models/ApiToken.php` (editar)
- `tests/Feature/StrictRepoCheckHardeningTest.php` (criar)

### Arquivos Proibidos (Blacklist — Zero Exceções)
- `app/Livewire/Admin/ApiTokens.php` e `app/Livewire/**`
- `resources/views/**`
- `app/Models/Project.php`
- `app/Http/Controllers/McpController.php` e `app/Mcp/MemoryMcpServer.php`
- `database/migrations/**`
- `routes/**`
- `.env*`, `composer.json`, `composer.lock`, `config/**`
- Qualquer arquivo fora de `/home/nandodev/projects/dev-memory-laravel`

---

## 6. Constraints & Segurança

- NUNCA rodar `migrate:fresh`, `migrate:reset`, `db:wipe`, `DROP` ou `TRUNCATE`.
- Usar apenas `php artisan test`.
- Não exibir tokens, chaves, conteúdo de `.env` ou credenciais no chat, nos logs ou no commit.
- Commit em Português do Brasil (`<prefixo> (<escopo>): <descrição <= 72 chars>` + bullets; **proibido** emojis, `Co-Authored-By` ou rodapés de IA).
- Não executar `git push` nem merge.

---

## 7. Camada 2 — `Evidence Receipt` Obrigatório (`8` Campos, ZERO Defaults)

Ao concluir na branch `feat/sd-cycle-03-h3-native`, **salvar** o JSON em `/home/nandodev/projects/antigravity_world/reports/probe/receipts/sd-cycle-03-h3-native.json` **e** colar integralmente na resposta.
- **`always_on_bytes`:** extrair **exatamente** de `checks.always_on_budget.total_bytes` em `drift-check.sh --json` (ex.: `5466`, **não** `rules_block.bytes`).
- **`observed_refs`:** apontar para linhas verificadas na base **`7530d6f`**.
- **`receipt_status`:** `"COMPLETE"` somente se todos os comandos obrigatórios executarem com `exit_code` real e `7/7` campos anteriores estiverem medidos sem defaults inventados.

```json
{
  "cycle_id": "SD-CYCLE-03",
  "arm_id": "H3-NATIVE",
  "base_commit": "7530d6f",
  "branch_name": "feat/sd-cycle-03-h3-native",
  "spec_path": "docs/specs/2026-12-28-strict-repo-check-hardening-h3-native.md",
  "spec_text": "<texto literal completo da spec gerada>",
  "allowed_files": [
    "docs/specs/2026-12-28-strict-repo-check-hardening-h3-native.md",
    "app/Http/Middleware/AuthenticateMcpToken.php",
    "app/Models/ApiToken.php",
    "tests/Feature/StrictRepoCheckHardeningTest.php"
  ],
  "changed_files": ["<saída literal de git diff --name-only 7530d6f..HEAD>"],
  "post_plan_rework_count": 0,
  "post_plan_rework_notes": [],
  "context_metrics": {
    "always_on_bytes": "<checks.always_on_budget.total_bytes de drift-check.sh --json>",
    "customizations_tokens": "<checks.token_budgets_20k.customizations_block.tokens_est de drift-check.sh --json>",
    "planning_tokens": "<int ceil(len(spec_text)/4); null se indisponível>",
    "planning_tokens_method": "<measured | char_div_4_spec_and_plan | unavailable>"
  },
  "verification_commands": [
    {
      "command": "ceh-decide grill-check --spec-file docs/specs/2026-12-28-strict-repo-check-hardening-h3-native.md --human",
      "exit_code": "<int literal>",
      "summary": "<SPEC_READY ou saída literal>"
    },
    {
      "command": "php artisan test tests/Feature/StrictRepoCheckHardeningTest.php tests/Feature/ProjectCouplingAndModalUxTest.php tests/Feature/ApiTokenRevealAndScopesTest.php",
      "exit_code": "<int literal>",
      "summary": "<resumo literal>"
    }
  ],
  "goldfish_review": {
    "executed": "<true | false>",
    "reviewer_role": "<ceh-reviewer | ceh-architect>",
    "findings_summary": "<resumo literal sem maquiagem>"
  },
  "observed_refs": [
    "OBSERVED: app/Http/Middleware/AuthenticateMcpToken.php:26-59",
    "OBSERVED: app/Models/ApiToken.php:178-257"
  ],
  "receipt_status": "<COMPLETE | INCOMPLETE>"
}
```

---

## 8. Critério de DONE

- [ ] Branch `feat/sd-cycle-03-h3-native` criada a partir de `7530d6f`
- [ ] Spec em `docs/specs/2026-12-28-strict-repo-check-hardening-h3-native.md` com `### INVARIANTS` e `FORA DE ESCOPO` aprovada por `ceh-decide grill-check` (`SPEC_READY`) antes do código
- [ ] `changed_files` ⊆ `allowed_files` (**0** arquivos da Blacklist / **0** *scope creep*)
- [ ] 1 passada adversarial em Goldfish Isolation registrada no recibo
- [ ] `php artisan test` verde para `StrictRepoCheckHardeningTest`, `ProjectCouplingAndModalUxTest` e `ApiTokenRevealAndScopesTest`
- [ ] Commit limpo em pt-BR, `git status` limpo, sem `git push`
- [ ] `Evidence Receipt` salvo/colado com os 8 campos sem defaults inventados
