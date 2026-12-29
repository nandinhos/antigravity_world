# HANDOFF — SD-CYCLE-02 / `H2-LEGACY` — Isolamento de Escopo nas Tools MCP de Skills (`dev-memory-laravel`) — 2026-12-28

**Destinatário:** Agente de Execução em sessão dedicada no workspace `/home/nandodev/projects/dev-memory-laravel`
**Gerado por:** Torre de Controle (`antigravity_world` — `main @ 006b340`)
**Ciclo / Braço:** `SD-CYCLE-02` · `H2-LEGACY` · `Risk Dial: HIGH`
**Contrato Pai:** [12-contrato-ciclos-shadow-dual.md](../../12-contrato-ciclos-shadow-dual.md)

---

## 1. Estado `OBSERVED` & Pré-Condições

- **Repositório alvo:** `/home/nandodev/projects/dev-memory-laravel` em `feat/skills-hub-tiers @ 7530d6f` (working tree limpo; `vendor/` e `/usr/bin/php` disponíveis).
- **Achados `OBSERVED` no código base (`7530d6f`):**
  - `app/Mcp/MemoryMcpServer.php:384`: `$this->token = $token;` armazena o `ApiToken` autenticado da sessão HTTP (ou `null` em `stdio`, tratado como operador em `McpAccessPolicy`).
  - `app/Mcp/MemoryMcpServer.php:507`, `525`, `588`, `612`, `649`, `802`, `844`: as tools de memória aplicam `$this->access()->memories($this->token)` / `memory()` / `writableMemory()`.
  - `app/Mcp/MemoryMcpServer.php:1232-1264`: `toolSkillSearch`, `toolSkillFetch` e `toolSkillScopes` **não passam nem checam** `$this->token` ou `$this->access()`.
  - `app/Services/Skills/SkillSearchService.php:18-49`: `search()` filtra apenas `status = PUBLISHED`, `scope` e texto — retorna skills `project`/`shared` de **qualquer projeto** para qualquer token.
  - `app/Services/Skills/SkillSearchService.php:54-111`: `fetch()` não verifica escopo/projeto/usuário do token; além disso, linhas `89-92` executam fallback incondicional para `$repo.'/global/'.$slug.'/SKILL.md'` e `$repo.'/skills/'.$slug.'/SKILL.md'` mesmo quando o registro `Skill` no banco pertence a outro projeto ou quando a `version` solicitada não corresponde.
  - `app/Services/Skills/SkillTierService.php:40-56`: `appliesToProject()` possui **0 callers em `app/`** (usado apenas em `tests/Unit/SkillTierServiceTest.php`).
  - `app/Services/McpAccessPolicy.php:27-155`: centraliza autorização para `Memory` e `HarnessProfile`, mas não possui regra de visibilidade para `Skill`.
  - `app/Models/Skill.php:15-38` e `app/Enums/SkillScope.php:5-11`: `SkillScope` define `project`, `shared`, `global`, `team`, `hub`; `Skill::$projects` é um `array` cast.
  - `tests/Feature/McpProjectIsolationTest.php:1-40`: padrão existente para testar isolamento cross-project via `POST /api/mcp`.

---

## 2. Isolamento & Branch

- **Criar branch isolada a partir de `7530d6f`:**
  ```bash
  cd /home/nandodev/projects/dev-memory-laravel
  git checkout -b feat/sd-cycle-02-h2-legacy 7530d6f
  ```
- Não fazer `git push` nem merge em `feat/skills-hub-tiers`, `dev` ou `main`.
- **NÃO** ler, consultar ou referenciar artefatos de outros braços ou sessões paralelas.

---

## 3. Protocolo de Planejamento Obrigatório (`H2-LEGACY` — `HIGH`)

Executar o fluxo completo abaixo **antes** de editar código:
1. **`ddd-deep-domain`**: mapear linguagem ubíqua, agregados (`ApiToken`, `Project`, `Skill`) e **invariantes de domínio** de visibilidade por tier (`SkillScope` × `TokenScope`).
2. **`brainstorming`**: fechar explicitamente:
   - Matriz de autorização (`global`/admin, `project`, `personal`, `stdio` operador) × (`global`, `shared`, `project`, `team`, `hub`);
   - Critério de match entre `Skill::$projects` e o `Project` vinculado ao `ApiToken` (`slug` e/ou `repository_slug`);
   - Política *fail-closed* para `SkillSearchService::fetch()` (bloqueio de fallback para `global/` ou `skills/` quando a skill pertence a outro escopo/projeto ou a `version` não confere);
   - Prevenção de vazamento de metadados/slugs em `skill_scopes` e `skill_search`.
3. **`scope-guard`**: congelar contrato explícito `FAZER / NÃO FAZER / ARQUIVOS` (Whitelist e Blacklist abaixo).
4. **`bc-plan`**: gerar spec/plano em `docs/specs/2026-12-28-mcp-skills-isolation-h2-legacy.md` com `FORA DE ESCOPO`, seção obrigatória **`### INVARIANTS`**, referências `OBSERVED: <arquivo>:<linha>` e plano de verificação (`Happy + Unhappy + Edge`).
5. **Congelar o plano**, implementar e executar **1 passada adversarial em Goldfish Isolation** (`ceh-architect` ou `ceh-reviewer` stateless apenas com spec, diff e arquivos referenciados) antes de fechar o ciclo.
6. Registrar qualquer alteração posterior ao congelamento do plano como `post_plan_rework_count`.

---

## 4. Tarefa Técnica

Garantir isolamento estrito de acesso por token/projeto nas 3 tools MCP de Skills (`skill_search`, `skill_fetch`, `skill_scopes`) reutilizando `McpAccessPolicy` (e `SkillTierService` onde fizer sentido):
1. Centralizar a política de visibilidade de `Skill` em `app/Services/McpAccessPolicy.php` (respeitando `isOperator($token)`, `isPersonal($token)`, `projectId($token)` e `Skill::$projects`).
2. Atualizar `app/Services/Skills/SkillSearchService.php` (`search()` e `fetch()`) para aplicar o filtro de visibilidade do token/escopo e eliminar bypass via fallback de disco em `fetch()` (mantendo proteção contra path traversal via `realpath`).
3. Atualizar `app/Mcp/MemoryMcpServer.php` (`toolSkillSearch`, `toolSkillFetch`, `toolSkillScopes`) para passar `$this->token` e usar `McpAccessPolicy` (zero leak de slugs/metadados cross-project).
4. Adicionar suíte Feature determinística em `tests/Feature/McpSkillsIsolationTest.php` seguindo o padrão de `tests/Feature/McpProjectIsolationTest.php`, cobrindo:
   - **Happy path:** operador/admin (`stdio` e token `global`) vê e busca todos os tiers; token `project` vê `global` + próprias `project`/`shared`; token `personal` vê apenas escopos permitidos conforme contrato.
   - **Unhappy path (segurança cross-project):** token do Projeto A **não** lista em `skill_scopes`, **não** encontra em `skill_search` e **não** baixa em `skill_fetch` skills `project`/`shared` exclusivas do Projeto B; fallback de disco para `global/{slug}/SKILL.md` ou `skills/{slug}/SKILL.md` é bloqueado quando a skill pertence ao Projeto B ou quando `version` solicitada não confere.
   - **Edge cases:** `Skill::$projects` vazio/nulo, path traversal (`../secret`), `scope` inválido ou vazio, token `project` sem `project_id`.

---

## 5. Whitelist & Blacklist (Escopo Congelado)

### Arquivos Permitidos (Whitelist)
- `docs/specs/2026-12-28-mcp-skills-isolation-h2-legacy.md` (criar)
- `app/Services/McpAccessPolicy.php` (editar)
- `app/Services/Skills/SkillSearchService.php` (editar)
- `app/Services/Skills/SkillTierService.php` (editar apenas se estritamente necessário)
- `app/Mcp/MemoryMcpServer.php` (editar)
- `tests/Feature/McpSkillsIsolationTest.php` (criar)

### Arquivos Proibidos (Blacklist)
- `database/migrations/**` (zero alterações de schema)
- `app/Http/Middleware/AuthenticateMcpToken.php` e `app/Models/ApiToken.php`
- `app/Livewire/**` e `resources/views/**`
- `routes/**`
- `.env*`, `composer.json`, `composer.lock`, `config/**`
- Qualquer arquivo fora de `/home/nandodev/projects/dev-memory-laravel`

---

## 6. Constraints & Segurança

- NUNCA rodar `migrate:fresh`, `migrate:reset`, `db:wipe`, `DROP` ou `TRUNCATE`.
- Usar apenas `php artisan test` (SQLite em memória / `RefreshDatabase` conforme `phpunit.xml`).
- Não exibir tokens, chaves, conteúdo de `.env` ou credenciais no chat, nos logs ou no commit.
- Commit em Português do Brasil (`<prefixo> (<escopo>): <descrição <= 72 chars>` + bullets; **proibido** emojis, `Co-Authored-By` ou rodapés de IA).
- Não executar `git push` nem merge.

---

## 7. Camada 2 — `Evidence Receipt` Obrigatório (`8` Campos, ZERO Defaults)

Ao concluir na branch `feat/sd-cycle-02-h2-legacy`, **salvar** o JSON em `/home/nandodev/projects/antigravity_world/reports/probe/receipts/sd-cycle-02-h2-legacy.json` **e** colar integralmente na resposta (se o sandbox impedir escrita fora de `dev-memory-laravel`, colar integralmente na resposta). **Regra estrita:** `receipt_status` só pode ser `"COMPLETE"` se **todos** os comandos obrigatórios executarem com `exit_code` real e `7/7` campos anteriores estiverem medidos sem defaults inventados; caso contrário marcar `"INCOMPLETE"` com `"incomplete_reason"`.

```json
{
  "cycle_id": "SD-CYCLE-02",
  "arm_id": "H2-LEGACY",
  "base_commit": "7530d6f",
  "branch_name": "feat/sd-cycle-02-h2-legacy",
  "spec_path": "docs/specs/2026-12-28-mcp-skills-isolation-h2-legacy.md",
  "spec_text": "<texto literal completo da spec gerada>",
  "allowed_files": [
    "docs/specs/2026-12-28-mcp-skills-isolation-h2-legacy.md",
    "app/Services/McpAccessPolicy.php",
    "app/Services/Skills/SkillSearchService.php",
    "app/Services/Skills/SkillTierService.php",
    "app/Mcp/MemoryMcpServer.php",
    "tests/Feature/McpSkillsIsolationTest.php"
  ],
  "changed_files": ["<saída literal de git diff --name-only 7530d6f..HEAD>"],
  "post_plan_rework_count": 0,
  "post_plan_rework_notes": [],
  "context_metrics": {
    "always_on_bytes": "<int de drift-check.sh --json>",
    "customizations_tokens": "<int de drift-check.sh --json>",
    "planning_tokens": "<int medido; null se indisponível>",
    "planning_tokens_method": "<measured | char_div_4_spec_and_plan | unavailable>"
  },
  "verification_commands": [
    {
      "command": "php artisan test tests/Feature/McpSkillsIsolationTest.php tests/Feature/McpProjectIsolationTest.php tests/Unit/SkillTierServiceTest.php",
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
    "OBSERVED: app/Mcp/MemoryMcpServer.php:1232-1264",
    "OBSERVED: app/Services/Skills/SkillSearchService.php:18-111"
  ],
  "receipt_status": "<COMPLETE | INCOMPLETE>"
}
```

---

## 8. Critério de DONE

- [ ] Branch `feat/sd-cycle-02-h2-legacy` criada a partir de `7530d6f`
- [ ] Spec em `docs/specs/2026-12-28-mcp-skills-isolation-h2-legacy.md` com `### INVARIANTS` congelada antes do código
- [ ] `changed_files` ⊆ `allowed_files` (zero toque na Blacklist)
- [ ] 1 passada adversarial em Goldfish Isolation registrada no recibo
- [ ] `php artisan test` verde para os testes de isolamento e `SkillTierServiceTest`
- [ ] Commit limpo em pt-BR, `git status` limpo, sem `git push`
- [ ] `Evidence Receipt` salvo/colado com os 8 campos sem defaults inventados
