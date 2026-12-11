#!/usr/bin/env bash
set -euo pipefail

# QW-04 — Drift Check Unificado Somente Leitura
# 100% somente leitura / zero mutação.

OUTPUT_JSON=0

usage() {
  cat <<'EOF'
Usage: drift-check.sh [--json] [--help]

Executa 6 checagens determinísticas somente leitura do ecossistema Antigravity:
  1. Estado Git dos 3 repositórios principais
  2. Ausência de paths hardcoded quebrados em hooks_dispatcher.py
  3. Orçamento de bytes always_on nos repos fonte e no runtime instalado (<= 22000 bytes)
  4. Integridade de ~/.gemini/config/hooks.json e wrappers em ~/.gemini/antigravity/bin/
  5. Ausência de symlinks quebrados em ~/.gemini/config/skills/
  6. Paridade de superfícies (CLI agy, mcp_config.json, ceh_core.api repo/runtime, APP=UNKNOWN)

Exit codes:
  0  Todas as checagens passaram (PASS)
  1  Uma ou mais checagens falharam (FAIL)
  2  Argumento inválido
EOF
}

for arg in "$@"; do
  case "$arg" in
    --json)
      OUTPUT_JSON=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Erro: argumento desconhecido '$arg'" >&2
      usage >&2
      exit 2
      ;;
  esac
done

PROJECTS_ROOT="${ANTIGRAVITY_PROJECTS_DIR:-${HOME}/projects}"
if [[ -d "${PROJECTS_ROOT}/antigravity-clearer-engineering-harness" ]]; then
  CORE_REPO="${PROJECTS_ROOT}/antigravity-clearer-engineering-harness"
else
  CORE_REPO="${PROJECTS_ROOT}/clearer-engineering-harness"
fi
ENH_REPO="${PROJECTS_ROOT}/antigravity-harness-enhancements"
BENCH_REPO="${PROJECTS_ROOT}/benchmark-antigravity"
DISPATCHER_FILE="${ENH_REPO}/hooks/hooks_dispatcher.py"
CORE_RULES_DIR="${CORE_REPO}/clearer-engineering/rules"
ENH_RULES_DIR="${ENH_REPO}/rules"
HOOKS_JSON="${HOME}/.gemini/config/hooks.json"
BIN_DIR="${HOME}/.gemini/antigravity/bin"
SKILLS_DIR="${HOME}/.gemini/config/skills"
MCP_AGY_JSON="${HOME}/.gemini/antigravity/mcp_config.json"
MCP_CFG_JSON="${HOME}/.gemini/config/mcp_config.json"
CEH_CORE_API="${CORE_REPO}/clearer-engineering/scripts/ceh_core/api.py"
RUNTIME_CORE_RULES_DIR="${HOME}/.gemini/config/plugins/clearer-engineering/rules"
RUNTIME_ENH_RULES_DIR="${HOME}/.gemini/config/rules"
RUNTIME_CEH_CORE_API="${HOME}/.gemini/config/plugins/clearer-engineering/scripts/ceh_core/api.py"
BUDGET_LIMIT=22000

OVERALL_STATUS="PASS"
EXIT_CODE=0

mark_fail() {
  OVERALL_STATUS="FAIL"
  EXIT_CODE=1
}

# ---------------------------------------------------------------------------
# Check 1: Existência, branch atual e git describe dos 3 repositórios
# ---------------------------------------------------------------------------
CHECK1_STATUS="PASS"
REPOS_REPORT_LINES=()

for repo in "$CORE_REPO" "$ENH_REPO" "$BENCH_REPO"; do
  repo_name="$(basename "$repo")"
  if [[ -d "$repo" ]] && git -C "$repo" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    branch="$(git -C "$repo" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "UNKNOWN")"
    describe="$(git -C "$repo" describe --tags --always --dirty 2>/dev/null || echo "UNKNOWN")"
    REPOS_REPORT_LINES+=("${repo_name}|${repo}|true|${branch}|${describe}")
  elif [[ "$repo" == "$BENCH_REPO" && ! -e "$repo" ]]; then
    REPOS_REPORT_LINES+=("${repo_name}|${repo}|false|OPTIONAL|Probe Lab nao clonado nesta maquina")
  else
    CHECK1_STATUS="FAIL"
    mark_fail
    REPOS_REPORT_LINES+=("${repo_name}|${repo}|false||")
  fi
done

# ---------------------------------------------------------------------------
# Check 2: Ausência de path hardcoded quebrado em hooks_dispatcher.py
# ---------------------------------------------------------------------------
CHECK2_STATUS="PASS"
CHECK2_EXISTS="true"
CHECK2_MATCHES=()

if [[ ! -f "$DISPATCHER_FILE" ]]; then
  CHECK2_STATUS="FAIL"
  CHECK2_EXISTS="false"
  mark_fail
else
  while IFS= read -r line; do
    [[ -n "$line" ]] && CHECK2_MATCHES+=("$line")
  done < <(grep -nE 'antigravity-clearer-engineering-harness|DEV_CEH_SCRIPTS' "$DISPATCHER_FILE" || true)

  if (( ${#CHECK2_MATCHES[@]} > 0 )); then
    CHECK2_STATUS="FAIL"
    mark_fail
  fi
fi

# ---------------------------------------------------------------------------
# Check 3: Soma de bytes always_on (Core + Enhancements <= 22000)
# ---------------------------------------------------------------------------
CHECK3_STATUS="PASS"
CORE_BYTES=0
ENH_BYTES=0

is_always_on_rule() {
  local file="$1"
  local first_line
  first_line="$(head -n 1 "$file" | tr -d '\r')"
  if [[ "$first_line" != "---" ]]; then
    return 0
  fi
  local trig
  trig="$(awk 'NR==1{next} /^---[[:space:]]*$/{exit} /^[[:space:]]*trigger[[:space:]]*:/{sub(/^[[:space:]]*trigger[[:space:]]*:[[:space:]]*/, ""); gsub(/["'\''[:space:]]/, ""); print; exit}' "$file")"
  [[ -z "$trig" || "$trig" == "always_on" ]]
}

sum_md_bytes() {
  local dir="$1"
  local total=0
  if [[ -d "$dir" ]]; then
    local f
    shopt -s nullglob
    for f in "$dir"/*.md; do
      if [[ -f "$f" ]] && is_always_on_rule "$f"; then
        local sz
        sz="$(wc -c < "$f" | tr -d '[:space:]')"
        total=$(( total + sz ))
      fi
    done
    shopt -u nullglob
  fi
  echo "$total"
}

CORE_BYTES="$(sum_md_bytes "$CORE_RULES_DIR")"
ENH_BYTES="$(sum_md_bytes "$ENH_RULES_DIR")"
TOTAL_BYTES=$(( CORE_BYTES + ENH_BYTES ))

RUNTIME_CORE_BYTES="$(sum_md_bytes "$RUNTIME_CORE_RULES_DIR")"
RUNTIME_ENH_BYTES="$(sum_md_bytes "$RUNTIME_ENH_RULES_DIR")"
RUNTIME_TOTAL_BYTES=$(( RUNTIME_CORE_BYTES + RUNTIME_ENH_BYTES ))
RUNTIME_GUARDRAILS_SYNCED="false"
if [[ -f "${ENH_RULES_DIR}/guardrails-safety.md" && -f "${RUNTIME_ENH_RULES_DIR}/guardrails-safety.md" ]] && \
   diff -q "${ENH_RULES_DIR}/guardrails-safety.md" "${RUNTIME_ENH_RULES_DIR}/guardrails-safety.md" >/dev/null 2>&1; then
  RUNTIME_GUARDRAILS_SYNCED="true"
fi

if [[ ! -d "$CORE_RULES_DIR" || ! -d "$ENH_RULES_DIR" || "$TOTAL_BYTES" -gt "$BUDGET_LIMIT" || \
      ! -d "$RUNTIME_CORE_RULES_DIR" || ! -d "$RUNTIME_ENH_RULES_DIR" || "$RUNTIME_TOTAL_BYTES" -gt "$BUDGET_LIMIT" || \
      "$RUNTIME_GUARDRAILS_SYNCED" != "true" ]]; then
  CHECK3_STATUS="FAIL"
  mark_fail
fi

# ---------------------------------------------------------------------------
# Check 4: Estado de ~/.gemini/config/hooks.json, contrato context-mode, rtk e wrappers
# ---------------------------------------------------------------------------
CHECK4_STATUS="PASS"
HOOKS_JSON_EXISTS="false"
HOOKS_JSON_VALID="false"
BIN_DIR_EXISTS="false"
RTK_AVAILABLE="false"
WRAPPERS_FOUND=()
LEGACY_HOOK_CALLS=()

if [[ -f "$HOOKS_JSON" ]]; then
  HOOKS_JSON_EXISTS="true"
  if python3 -c 'import json, sys; json.load(open(sys.argv[1], "r", encoding="utf-8"))' "$HOOKS_JSON" >/dev/null 2>&1; then
    HOOKS_JSON_VALID="true"
    while IFS= read -r legacy; do
      [[ -n "$legacy" ]] && LEGACY_HOOK_CALLS+=("$legacy")
    done < <(python3 - "$HOOKS_JSON" <<'PYEOF'
import json, sys
d = json.load(open(sys.argv[1], "r", encoding="utf-8"))
for k, v in d.items():
    if isinstance(v, dict) and v.get("enabled"):
        for ev in v.values():
            if isinstance(ev, list):
                for g in ev:
                    if isinstance(g, dict):
                        for h in g.get("hooks", []):
                            cmd = str(h.get("command", "")) if isinstance(h, dict) else ""
                            if "context-mode" in cmd and "antigravity-cli" in cmd:
                                print(f"hooks.json:{k}:{cmd}")
PYEOF
)
  else
    CHECK4_STATUS="FAIL"
    mark_fail
  fi
else
  CHECK4_STATUS="FAIL"
  mark_fail
fi

if [[ -f "$DISPATCHER_FILE" ]]; then
  while IFS= read -r legacy; do
    [[ -n "$legacy" ]] && LEGACY_HOOK_CALLS+=("hooks_dispatcher.py:${legacy}")
  done < <(grep -nE 'context-mode.*antigravity-cli|antigravity-cli.*(pretooluse|posttooluse)' "$DISPATCHER_FILE" || true)
fi

if (( ${#LEGACY_HOOK_CALLS[@]} > 0 )); then
  CHECK4_STATUS="FAIL"
  mark_fail
fi

if command -v rtk >/dev/null 2>&1 || [[ -x "${HOME}/.local/bin/rtk" ]]; then
  RTK_AVAILABLE="true"
else
  CHECK4_STATUS="FAIL"
  mark_fail
fi

if [[ -d "$BIN_DIR" ]]; then
  BIN_DIR_EXISTS="true"
  while IFS= read -r entry; do
    [[ -n "$entry" ]] && WRAPPERS_FOUND+=("$(basename "$entry")")
  done < <(find "$BIN_DIR" -maxdepth 1 \( -type f -o -type l \) -executable 2>/dev/null | sort)
  if (( ${#WRAPPERS_FOUND[@]} == 0 )); then
    CHECK4_STATUS="FAIL"
    mark_fail
  fi
else
  CHECK4_STATUS="FAIL"
  mark_fail
fi

# ---------------------------------------------------------------------------
# Check 5: Detecção de symlinks quebrados em ~/.gemini/config/skills/
# ---------------------------------------------------------------------------
CHECK5_STATUS="PASS"
SKILLS_DIR_EXISTS="false"
BROKEN_SYMLINKS=()

if [[ -d "$SKILLS_DIR" ]]; then
  SKILLS_DIR_EXISTS="true"
  while IFS= read -r link; do
    [[ -n "$link" ]] && BROKEN_SYMLINKS+=("$link")
  done < <(find "$SKILLS_DIR" -type l ! -exec test -e {} \; -print 2>/dev/null | sort)

  if (( ${#BROKEN_SYMLINKS[@]} > 0 )); then
    CHECK5_STATUS="FAIL"
    mark_fail
  fi
else
  CHECK5_STATUS="FAIL"
  mark_fail
fi

# ---------------------------------------------------------------------------
# Check 6: Paridade de superfícies (CLI agy, mcp_config.json, ceh_core.api, APP=UNKNOWN)
# ---------------------------------------------------------------------------
CHECK6_STATUS="PASS"
AGY_AVAILABLE="false"
AGY_BIN_PATH=""
if AGY_RESOLVED="$(command -v agy 2>/dev/null)" && [[ -x "$AGY_RESOLVED" ]]; then
  AGY_AVAILABLE="true"
  AGY_BIN_PATH="$AGY_RESOLVED"
elif [[ -x "${HOME}/.local/bin/agy" ]]; then
  AGY_AVAILABLE="true"
  AGY_BIN_PATH="${HOME}/.local/bin/agy"
else
  CHECK6_STATUS="FAIL"
  mark_fail
fi

MCP_AGY_EXISTS="false"
MCP_AGY_VALID="false"
MCP_CFG_EXISTS="false"
MCP_CFG_VALID="false"
MCP_ANY_EXISTS="false"

if [[ -f "$MCP_AGY_JSON" ]]; then
  MCP_AGY_EXISTS="true"
  MCP_ANY_EXISTS="true"
  if python3 -c 'import json, sys; json.load(open(sys.argv[1], "r", encoding="utf-8"))' "$MCP_AGY_JSON" >/dev/null 2>&1; then
    MCP_AGY_VALID="true"
  else
    CHECK6_STATUS="FAIL"
    mark_fail
  fi
fi

if [[ -f "$MCP_CFG_JSON" ]]; then
  MCP_CFG_EXISTS="true"
  MCP_ANY_EXISTS="true"
  if python3 -c 'import json, sys; json.load(open(sys.argv[1], "r", encoding="utf-8"))' "$MCP_CFG_JSON" >/dev/null 2>&1; then
    MCP_CFG_VALID="true"
  else
    CHECK6_STATUS="FAIL"
    mark_fail
  fi
fi

if [[ "$MCP_ANY_EXISTS" != "true" ]]; then
  CHECK6_STATUS="FAIL"
  mark_fail
fi

CEH_CORE_API_EXISTS="false"
if [[ -f "$CEH_CORE_API" ]]; then
  CEH_CORE_API_EXISTS="true"
else
  CHECK6_STATUS="FAIL"
  mark_fail
fi

RUNTIME_CEH_CORE_API_EXISTS="false"
if [[ -f "$RUNTIME_CEH_CORE_API" ]]; then
  RUNTIME_CEH_CORE_API_EXISTS="true"
else
  CHECK6_STATUS="FAIL"
  mark_fail
fi

APP_DESKTOP_STATUS="UNKNOWN"

# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
if (( OUTPUT_JSON == 1 )); then
  REPOS_DATA="$(printf '%s\n' "${REPOS_REPORT_LINES[@]}")"
  MATCHES_DATA="$(printf '%s\n' "${CHECK2_MATCHES[@]+"${CHECK2_MATCHES[@]}"}")"
  WRAPPERS_DATA="$(printf '%s\n' "${WRAPPERS_FOUND[@]+"${WRAPPERS_FOUND[@]}"}")"
  LEGACY_HOOKS_DATA="$(printf '%s\n' "${LEGACY_HOOK_CALLS[@]+"${LEGACY_HOOK_CALLS[@]}"}")"
  BROKEN_DATA="$(printf '%s\n' "${BROKEN_SYMLINKS[@]+"${BROKEN_SYMLINKS[@]}"}")"

  export OVERALL_STATUS CHECK1_STATUS CHECK2_STATUS CHECK2_EXISTS CHECK3_STATUS \
    CORE_BYTES ENH_BYTES TOTAL_BYTES RUNTIME_CORE_BYTES RUNTIME_ENH_BYTES \
    RUNTIME_TOTAL_BYTES RUNTIME_GUARDRAILS_SYNCED BUDGET_LIMIT CHECK4_STATUS HOOKS_JSON \
    HOOKS_JSON_EXISTS HOOKS_JSON_VALID BIN_DIR BIN_DIR_EXISTS RTK_AVAILABLE \
    CHECK5_STATUS SKILLS_DIR SKILLS_DIR_EXISTS DISPATCHER_FILE \
    CHECK6_STATUS AGY_AVAILABLE AGY_BIN_PATH MCP_AGY_JSON MCP_AGY_EXISTS \
    MCP_AGY_VALID MCP_CFG_JSON MCP_CFG_EXISTS MCP_CFG_VALID CEH_CORE_API \
    CEH_CORE_API_EXISTS RUNTIME_CEH_CORE_API RUNTIME_CEH_CORE_API_EXISTS \
    APP_DESKTOP_STATUS \
    REPOS_DATA MATCHES_DATA WRAPPERS_DATA LEGACY_HOOKS_DATA BROKEN_DATA

  python3 - <<'PYEOF'
import json
import os
from datetime import datetime, timezone

def split_lines(val):
    return [line for line in val.splitlines() if line.strip()]

repos = []
for row in split_lines(os.environ.get("REPOS_DATA", "")):
    parts = row.split("|", 4)
    if len(parts) == 5:
        name, path, exists, branch, describe = parts
        repos.append({
            "name": name,
            "path": path,
            "exists": exists == "true",
            "branch": branch or None,
            "describe": describe or None,
        })

payload = {
    "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "status": os.environ["OVERALL_STATUS"],
    "checks": {
        "repos_git_state": {
            "status": os.environ["CHECK1_STATUS"],
            "repositories": repos,
        },
        "no_hardcoded_paths": {
            "status": os.environ["CHECK2_STATUS"],
            "file": os.environ["DISPATCHER_FILE"],
            "exists": os.environ["CHECK2_EXISTS"] == "true",
            "matches": split_lines(os.environ.get("MATCHES_DATA", "")),
        },
        "always_on_budget": {
            "status": os.environ["CHECK3_STATUS"],
            "core_bytes": int(os.environ["CORE_BYTES"]),
            "enhancements_bytes": int(os.environ["ENH_BYTES"]),
            "total_bytes": int(os.environ["TOTAL_BYTES"]),
            "runtime_core_bytes": int(os.environ["RUNTIME_CORE_BYTES"]),
            "runtime_enhancements_bytes": int(os.environ["RUNTIME_ENH_BYTES"]),
            "runtime_total_bytes": int(os.environ["RUNTIME_TOTAL_BYTES"]),
            "runtime_guardrails_synced": os.environ["RUNTIME_GUARDRAILS_SYNCED"] == "true",
            "limit_bytes": int(os.environ["BUDGET_LIMIT"]),
        },
        "hooks_and_wrappers": {
            "status": os.environ["CHECK4_STATUS"],
            "hooks_json": {
                "path": os.environ["HOOKS_JSON"],
                "exists": os.environ["HOOKS_JSON_EXISTS"] == "true",
                "valid_json": os.environ["HOOKS_JSON_VALID"] == "true",
            },
            "wrappers_dir": {
                "path": os.environ["BIN_DIR"],
                "exists": os.environ["BIN_DIR_EXISTS"] == "true",
                "executables": split_lines(os.environ.get("WRAPPERS_DATA", "")),
            },
            "rtk_available": os.environ["RTK_AVAILABLE"] == "true",
            "legacy_hook_calls": split_lines(os.environ.get("LEGACY_HOOKS_DATA", "")),
        },
        "skills_symlinks": {
            "status": os.environ["CHECK5_STATUS"],
            "skills_dir": os.environ["SKILLS_DIR"],
            "exists": os.environ["SKILLS_DIR_EXISTS"] == "true",
            "broken_symlinks": split_lines(os.environ.get("BROKEN_DATA", "")),
        },
        "surface_parity": {
            "status": os.environ["CHECK6_STATUS"],
            "agy_cli": {
                "available": os.environ["AGY_AVAILABLE"] == "true",
                "path": os.environ["AGY_BIN_PATH"] or None,
            },
            "mcp_configs": {
                "antigravity": {
                    "path": os.environ["MCP_AGY_JSON"],
                    "exists": os.environ["MCP_AGY_EXISTS"] == "true",
                    "valid_json": os.environ["MCP_AGY_VALID"] == "true",
                },
                "config": {
                    "path": os.environ["MCP_CFG_JSON"],
                    "exists": os.environ["MCP_CFG_EXISTS"] == "true",
                    "valid_json": os.environ["MCP_CFG_VALID"] == "true",
                },
            },
            "ceh_core_api": {
                "path": os.environ["CEH_CORE_API"],
                "exists": os.environ["CEH_CORE_API_EXISTS"] == "true",
            },
            "runtime_ceh_core_api": {
                "path": os.environ["RUNTIME_CEH_CORE_API"],
                "exists": os.environ["RUNTIME_CEH_CORE_API_EXISTS"] == "true",
            },
            "app_desktop_status": os.environ["APP_DESKTOP_STATUS"],
        },
    },
}

print(json.dumps(payload, indent=2, ensure_ascii=False))
PYEOF
  exit "$EXIT_CODE"
fi

echo "=== Antigravity Drift Check (Read-Only) ==="
echo ""
echo "[1/6] Repositorios Git: ${CHECK1_STATUS}"
for row in "${REPOS_REPORT_LINES[@]}"; do
  IFS='|' read -r name path exists branch describe <<< "$row"
  if [[ "$exists" == "true" ]]; then
    echo "  - ${name}: branch=${branch} describe=${describe}"
  elif [[ "$branch" == "OPTIONAL" ]]; then
    echo "  - ${name}: AUSENTE (opcional: Probe Lab nao clonado em ${path})"
  else
    echo "  - ${name}: AUSENTE ou nao-git (${path})"
  fi
done

echo ""
echo "[2/6] Ausencia de paths hardcoded em hooks_dispatcher.py: ${CHECK2_STATUS}"
if [[ "$CHECK2_EXISTS" == "false" ]]; then
  echo "  - Arquivo ausente: ${DISPATCHER_FILE}"
elif (( ${#CHECK2_MATCHES[@]} == 0 )); then
  echo "  - Nenhuma ocorrencia proibida encontrada em ${DISPATCHER_FILE}"
else
  echo "  - Ocorrencias encontradas em ${DISPATCHER_FILE}:"
  for m in "${CHECK2_MATCHES[@]}"; do
    echo "    * ${m}"
  done
fi

echo ""
echo "[3/6] Orcamento always_on (<= ${BUDGET_LIMIT} bytes): ${CHECK3_STATUS}"
echo "  - Repo Core bytes:         ${CORE_BYTES}"
echo "  - Repo Enhancements bytes: ${ENH_BYTES}"
echo "  - Repo Total bytes:        ${TOTAL_BYTES} / ${BUDGET_LIMIT}"
echo "  - Runtime Core bytes:      ${RUNTIME_CORE_BYTES}"
echo "  - Runtime Enh bytes:       ${RUNTIME_ENH_BYTES}"
echo "  - Runtime Total bytes:     ${RUNTIME_TOTAL_BYTES} / ${BUDGET_LIMIT}"
echo "  - guardrails-safety sync:  ${RUNTIME_GUARDRAILS_SYNCED}"

echo ""
echo "[4/6] Hooks JSON, contrato context-mode, rtk e wrappers bin: ${CHECK4_STATUS}"
echo "  - hooks.json (${HOOKS_JSON}): exists=${HOOKS_JSON_EXISTS} valid_json=${HOOKS_JSON_VALID}"
echo "  - rtk disponivel: ${RTK_AVAILABLE}"
if (( ${#LEGACY_HOOK_CALLS[@]} == 0 )); then
  echo "  - chamadas legadas context-mode antigravity-cli: 0"
else
  echo "  - chamadas legadas context-mode antigravity-cli (${#LEGACY_HOOK_CALLS[@]}):"
  for lh in "${LEGACY_HOOK_CALLS[@]}"; do
    echo "    * ${lh}"
  done
fi
if (( ${#WRAPPERS_FOUND[@]} > 0 )); then
  echo "  - wrappers (${BIN_DIR}): ${#WRAPPERS_FOUND[@]} encontrados (${WRAPPERS_FOUND[*]})"
else
  echo "  - wrappers (${BIN_DIR}): exists=${BIN_DIR_EXISTS} (nenhum executavel encontrado)"
fi

echo ""
echo "[5/6] Symlinks quebrados em ~/.gemini/config/skills/: ${CHECK5_STATUS}"
if [[ "$SKILLS_DIR_EXISTS" == "false" ]]; then
  echo "  - Diretorio ausente: ${SKILLS_DIR}"
elif (( ${#BROKEN_SYMLINKS[@]} == 0 )); then
  echo "  - Nenhum symlink quebrado encontrado"
else
  echo "  - Symlinks quebrados (${#BROKEN_SYMLINKS[@]}):"
  for l in "${BROKEN_SYMLINKS[@]}"; do
    echo "    * ${l}"
  done
fi

echo ""
echo "[6/6] Paridade de superficies (surface_parity): ${CHECK6_STATUS}"
echo "  - CLI agy: available=${AGY_AVAILABLE} path=${AGY_BIN_PATH:-none}"
echo "  - mcp_config (${MCP_AGY_JSON}): exists=${MCP_AGY_EXISTS} valid_json=${MCP_AGY_VALID}"
echo "  - mcp_config (${MCP_CFG_JSON}): exists=${MCP_CFG_EXISTS} valid_json=${MCP_CFG_VALID}"
echo "  - ceh_core.api (repo: ${CEH_CORE_API}): exists=${CEH_CORE_API_EXISTS}"
echo "  - ceh_core.api (runtime: ${RUNTIME_CEH_CORE_API}): exists=${RUNTIME_CEH_CORE_API_EXISTS}"
echo "  - APP Desktop 2.0: app_desktop_status=${APP_DESKTOP_STATUS}"

echo ""
echo "Resultado geral: ${OVERALL_STATUS} (exit ${EXIT_CODE})"
exit "$EXIT_CODE"
