#!/usr/bin/env bash
set -euo pipefail

# QW-04 — Drift Check Unificado Somente Leitura
# 100% somente leitura / zero mutação.

OUTPUT_JSON=0

usage() {
  cat <<'EOF'
Usage: drift-check.sh [--json] [--help]

Executa 9 checagens determinísticas somente leitura do ecossistema Antigravity:
  1. Estado Git dos 3 repositórios principais
  2. Ausência de paths hardcoded quebrados em hooks_dispatcher.py
  3. Orçamento de bytes always_on nos repos fonte e no runtime instalado (<= 22000 bytes)
  4. Integridade de ~/.gemini/config/hooks.json e wrappers em ~/.gemini/antigravity/bin/
  5. Ausência de symlinks quebrados em ~/.gemini/config/skills/
  6. Paridade de superfícies (CLI agy, mcp_config.json, ceh_core.api repo/runtime, APP=UNKNOWN)
  7. Varredura rasa de .agents/rules/ (detecta *.md em subpastas fora de .agents/rules.json)
  8. Limites de SKILL.md (WARN > 22000 B; FAIL > 46080 B ou > 800 linhas)
  9. Separação dos dois orçamentos de 20K tokens (Rules vs Customizations)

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
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORLD_REPO="$(cd "${SCRIPT_DIR}/.." && pwd)"
BUDGET_LIMIT=22000
SKILL_WARN_BYTES=22000
SKILL_FAIL_BYTES=46080
SKILL_FAIL_LINES=800
SKILL_INFO_LINES=500
SKILL_INFO_TOKENS=5000
TOKEN_BUDGET_LIMIT=20000
AGENTS_DIR="${HOME}/.gemini/config/agents"
WORKFLOWS_DIR="${HOME}/.gemini/config/workflows"
GLOBAL_WORKFLOWS_DIR="${HOME}/.gemini/antigravity/global_workflows"
PLUGINS_DIR="${HOME}/.gemini/config/plugins"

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
# Checks 7, 8 e 9 (Onda 5 — Somente Leitura via Python stdlib)
#   7. Varredura rasa de .agents/rules/ (subdiretórios fora de .agents/rules.json)
#   8. Limites de SKILL.md (WARN > 22000 B; FAIL > 46080 B ou > 800 linhas)
#   9. Separação dos dois orçamentos de 20K tokens (Rules vs Customizations)
# ---------------------------------------------------------------------------
export CORE_REPO ENH_REPO BENCH_REPO WORLD_REPO SKILLS_DIR AGENTS_DIR \
  WORKFLOWS_DIR GLOBAL_WORKFLOWS_DIR PLUGINS_DIR RUNTIME_CORE_RULES_DIR \
  RUNTIME_ENH_RULES_DIR CORE_RULES_DIR ENH_RULES_DIR MCP_AGY_JSON MCP_CFG_JSON \
  SKILL_WARN_BYTES SKILL_FAIL_BYTES SKILL_FAIL_LINES SKILL_INFO_LINES SKILL_INFO_TOKENS TOKEN_BUDGET_LIMIT

WAVE5_JSON="$(python3 - <<'PYEOF'
import json
import math
import os
import re
from pathlib import Path

def est_tokens(num_bytes: int) -> int:
    return math.ceil(num_bytes / 4) if num_bytes > 0 else 0

def strip_yaml_scalar(raw_val: str) -> str:
    s = raw_val.strip()
    if not s or s.startswith("#"):
        return ""
    if s[0] in ('"', "'"):
        q = s[0]
        idx = 1
        while idx < len(s):
            if s[idx] == "\\" and q == '"' and idx + 1 < len(s):
                idx += 2
                continue
            if s[idx] == q:
                return s[1:idx].strip()
            idx += 1
        return s[1:].strip()
    return re.sub(r"\s+#.*$", "", s).strip()

def parse_frontmatter_detailed(text: str) -> tuple[bool, dict[str, str], dict[str, str]]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return False, {}, {}
    data: dict[str, str] = {}
    val_types: dict[str, str] = {}
    current_key: str | None = None
    found_end = False
    for line in lines[1:]:
        if line.strip() == "---":
            found_end = True
            break
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if m:
            key = m.group(1).strip().lower()
            raw_val = m.group(2).strip()
            val = strip_yaml_scalar(raw_val)
            data[key] = val
            current_key = key
            if val.startswith("[") and val.endswith("]"):
                val_types[key] = "list"
            else:
                val_types[key] = "scalar"
        elif current_key and line.startswith((" ", "\t")):
            extra = line.strip()
            if not extra or extra in ("|-", ">-"):
                continue
            if extra.startswith("- "):
                val_types[current_key] = "list"
            elif re.match(r"^[A-Za-z0-9_-]+\s*:", extra) and val_types.get(current_key) == "scalar" and data[current_key] == "":
                val_types[current_key] = "dict"
            data[current_key] = (data[current_key] + " " + extra).strip()
    if not found_end:
        return False, {}, {}
    return True, data, val_types

def parse_frontmatter(text: str) -> dict[str, str]:
    _, data, _ = parse_frontmatter_detailed(text)
    return data

def is_always_on_file(path: Path) -> bool:
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    fm = parse_frontmatter(raw)
    trig = fm.get("trigger", "").replace(" ", "").lower()
    return trig == "" or trig == "always_on"

def collect_json_strings(obj: object, out: set[str]) -> None:
    if isinstance(obj, str):
        norm = obj.replace("\\", "/").strip()
        if norm:
            out.add(norm)
            out.add(norm.lstrip("./"))
    elif isinstance(obj, list):
        for item in obj:
            collect_json_strings(item, out)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            collect_json_strings(k, out)
            collect_json_strings(v, out)

# --- Check 7: Varredura rasa de .agents/rules/ ---
repo_candidates = [
    Path(os.environ["WORLD_REPO"]),
    Path(os.environ["CORE_REPO"]),
    Path(os.environ["ENH_REPO"]),
    Path(os.environ["BENCH_REPO"]),
]
home = Path.home()
scanned_dirs: list[str] = []
orphan_rules: list[dict[str, str]] = []
declared_nested_rules: list[Path] = []
rules_json_errors: list[str] = []

rule_roots: list[tuple[Path, Path | None]] = []
for repo in repo_candidates:
    rdir = repo / ".agents" / "rules"
    if rdir.is_dir():
        rule_roots.append((rdir, repo / ".agents" / "rules.json"))

global_rules_dir = Path(os.environ["RUNTIME_ENH_RULES_DIR"])
if global_rules_dir.is_dir():
    rule_roots.append((global_rules_dir, None))

rule_frontmatter_errors: list[dict[str, str]] = []
valid_rule_triggers = {"always_on", "model_decision", "glob", "manual"}

def check_rule_frontmatter(md: Path) -> None:
    try:
        raw = md.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return
    has_fm, fm, _ = parse_frontmatter_detailed(raw)
    if not has_fm:
        rule_frontmatter_errors.append({"file": str(md), "reason": "missing_frontmatter"})
        return
    trig = fm.get("trigger", "").replace(" ", "").lower()
    if trig not in valid_rule_triggers:
        rule_frontmatter_errors.append({"file": str(md), "reason": f"invalid_trigger:{trig or 'empty'}"})

for rdir, manifest_path in rule_roots:
    scanned_dirs.append(str(rdir))
    declared: set[str] = set()
    if manifest_path and manifest_path.is_file():
        try:
            loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
            collect_json_strings(loaded, declared)
        except (OSError, json.JSONDecodeError) as exc:
            rules_json_errors.append(f"{manifest_path}: {exc}")
    for md in sorted(rdir.rglob("*.md")):
        if not md.is_file():
            continue
        rel_from_rules = md.relative_to(rdir)
        if len(rel_from_rules.parts) < 2:
            check_rule_frontmatter(md)
            continue
        rel_str = rel_from_rules.as_posix()
        rel_agents = f"rules/{rel_str}"
        rel_dot = f".agents/rules/{rel_str}"
        if (
            rel_str in declared
            or rel_agents in declared
            or rel_dot in declared
            or str(md) in declared
        ):
            declared_nested_rules.append(md)
            check_rule_frontmatter(md)
            continue
        orphan_rules.append({
            "file": str(md),
            "relative": rel_str,
            "manifest": str(manifest_path) if manifest_path else None,
        })

check7_status = "FAIL" if (orphan_rules or rules_json_errors or rule_frontmatter_errors) else "PASS"

# --- Check 8: Limites de SKILL.md ---
warn_bytes = int(os.environ["SKILL_WARN_BYTES"])
fail_bytes = int(os.environ["SKILL_FAIL_BYTES"])
fail_lines = int(os.environ["SKILL_FAIL_LINES"])
info_lines = int(os.environ["SKILL_INFO_LINES"])
info_tokens = int(os.environ["SKILL_INFO_TOKENS"])
skills_dir = Path(os.environ["SKILLS_DIR"])

user_skill_files: list[Path] = []
seen_real: set[str] = set()
if skills_dir.is_dir():
    for root, dirs, files in os.walk(skills_dir, followlinks=True):
        depth = Path(root).relative_to(skills_dir).parts
        if len(depth) > 3:
            dirs[:] = []
            continue
        if "SKILL.md" in files:
            p = Path(root) / "SKILL.md"
            try:
                rp = str(p.resolve())
            except OSError:
                rp = str(p)
            if rp not in seen_real:
                seen_real.add(rp)
                user_skill_files.append(p)

skill_warn: list[dict[str, object]] = []
skill_fail: list[dict[str, object]] = []
skill_info: list[dict[str, object]] = []
skill_fm_errors: list[dict[str, object]] = []
skill_fm_warnings: list[dict[str, str]] = []
for p in sorted(user_skill_files):
    try:
        raw_bytes = p.read_bytes()
    except OSError:
        continue
    sz = len(raw_bytes)
    raw_text = raw_bytes.decode("utf-8", errors="replace")
    has_fm, fm, fm_types = parse_frontmatter_detailed(raw_text)
    fm_err_reasons: list[str] = []
    if not has_fm:
        fm_err_reasons.append("missing_frontmatter")
    else:
        if not fm.get("name"):
            fm_err_reasons.append("missing_name")
        if not fm.get("description"):
            fm_err_reasons.append("missing_description")
        if "version" in fm:
            skill_fm_warnings.append({"path": str(p), "reason": "top_level_version"})
        if "compatibility" in fm and fm_types.get("compatibility") in ("list", "dict"):
            skill_fm_warnings.append({"path": str(p), "reason": "non_string_compatibility"})
    if fm_err_reasons:
        skill_fm_errors.append({"path": str(p), "reasons": fm_err_reasons})
    lines_cnt = raw_bytes.count(b"\n") + (1 if raw_bytes and not raw_bytes.endswith(b"\n") else 0)
    tokens_est = est_tokens(sz)
    info_reasons: list[str] = []
    if lines_cnt > info_lines:
        info_reasons.append(f"lines>{info_lines}")
    if tokens_est > info_tokens:
        info_reasons.append(f"tokens_est>{info_tokens}")
    if info_reasons:
        skill_info.append({
            "path": str(p),
            "bytes": sz,
            "lines": lines_cnt,
            "tokens_est": tokens_est,
            "reasons": info_reasons,
        })
    entry = {
        "path": str(p),
        "bytes": sz,
        "lines": lines_cnt,
        "reasons": [],
    }
    reasons: list[str] = []
    if sz > fail_bytes:
        reasons.append(f"bytes>{fail_bytes}")
    if lines_cnt > fail_lines:
        reasons.append(f"lines>{fail_lines}")
    if reasons:
        entry["reasons"] = reasons
        skill_fail.append(entry)
    elif sz > warn_bytes:
        entry["reasons"] = [f"bytes>{warn_bytes}"]
        skill_warn.append(entry)

# Varredura informativa em plugins instalados (não altera status de user skills)
plugins_dir = Path(os.environ["PLUGINS_DIR"])
plugin_warn_count = 0
plugin_fail_count = 0
plugin_fail_list: list[dict[str, object]] = []
if plugins_dir.is_dir():
    for md in sorted(plugins_dir.rglob("SKILL.md")):
        if not md.is_file():
            continue
        try:
            raw_bytes = md.read_bytes()
        except OSError:
            continue
        sz = len(raw_bytes)
        lines_cnt = raw_bytes.count(b"\n") + (1 if raw_bytes and not raw_bytes.endswith(b"\n") else 0)
        if sz > fail_bytes or lines_cnt > fail_lines:
            plugin_fail_count += 1
            plugin_fail_list.append({"path": str(md), "bytes": sz, "lines": lines_cnt})
        elif sz > warn_bytes:
            plugin_warn_count += 1
        try:
            p_text = raw_bytes.decode("utf-8", errors="replace")
            p_has_fm, p_fm, p_types = parse_frontmatter_detailed(p_text)
            if p_has_fm:
                if "version" in p_fm:
                    skill_fm_warnings.append({"path": str(md), "reason": "top_level_version"})
                if "compatibility" in p_fm and p_types.get("compatibility") in ("list", "dict"):
                    skill_fm_warnings.append({"path": str(md), "reason": "non_string_compatibility"})
        except OSError:
            pass

if skill_fail or skill_fm_errors:
    check8_status = "FAIL"
elif skill_warn:
    check8_status = "WARN"
else:
    check8_status = "PASS"

# --- Check 9: Separação dos dois orçamentos de 20K tokens ---
token_limit = int(os.environ["TOKEN_BUDGET_LIMIT"])
token_warn_limit = int(token_limit * 0.85)

# Bloco A: Rules (AGENTS.md, GEMINI.md, .agents/rules/*.md e runtime always_on)
rules_files_seen: set[str] = set()
rules_items: list[dict[str, object]] = []
rules_total_bytes = 0

def add_rule_file(p: Path) -> None:
    global rules_total_bytes
    if not p.is_file():
        return
    try:
        rp = str(p.resolve())
    except OSError:
        rp = str(p)
    if rp in rules_files_seen:
        return
    if not is_always_on_file(p):
        return
    try:
        sz = p.stat().st_size
    except OSError:
        return
    rules_files_seen.add(rp)
    rules_total_bytes += sz
    rules_items.append({"path": str(p), "bytes": sz})

for rdir_env in ("RUNTIME_CORE_RULES_DIR", "RUNTIME_ENH_RULES_DIR"):
    rd = Path(os.environ[rdir_env])
    if rd.is_dir():
        for md in sorted(rd.glob("*.md")):
            add_rule_file(md)

if not rules_items:
    for rdir_env in ("CORE_RULES_DIR", "ENH_RULES_DIR"):
        rd = Path(os.environ[rdir_env])
        if rd.is_dir():
            for md in sorted(rd.glob("*.md")):
                add_rule_file(md)

for extra_md in (
    home / ".gemini" / "AGENTS.md",
    home / ".gemini" / "GEMINI.md",
    Path(os.environ["WORLD_REPO"]) / "AGENTS.md",
    Path(os.environ["WORLD_REPO"]) / "GEMINI.md",
):
    add_rule_file(extra_md)

world_dot_rules = Path(os.environ["WORLD_REPO"]) / ".agents" / "rules"
if world_dot_rules.is_dir():
    for md in sorted(world_dot_rules.glob("*.md")):
        add_rule_file(md)

for md in sorted(declared_nested_rules):
    add_rule_file(md)

rules_tokens_est = est_tokens(rules_total_bytes)
if rules_tokens_est > token_limit:
    rules_budget_status = "FAIL"
elif rules_tokens_est > token_warn_limit:
    rules_budget_status = "WARN"
else:
    rules_budget_status = "PASS"

# Bloco B: Customizations (name + path + description de user skills, subagentes, workflows, MCP names)
cust_breakdown = {
    "skills": {"count": 0, "bytes": 0, "tokens_est": 0},
    "agents": {"count": 0, "bytes": 0, "tokens_est": 0},
    "workflows": {"count": 0, "bytes": 0, "tokens_est": 0},
    "mcp_servers": {"count": 0, "bytes": 0, "tokens_est": 0, "eager_servers": []},
}

def meta_bytes(name: str, path: str, desc: str) -> int:
    return len(f"- {name} ({path}): {desc}\n".encode("utf-8"))

for p in sorted(user_skill_files):
    try:
        raw = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        continue
    fm = parse_frontmatter(raw)
    name = fm.get("name") or p.parent.name
    desc = fm.get("description", "")
    b = meta_bytes(name, str(p), desc)
    cust_breakdown["skills"]["count"] += 1
    cust_breakdown["skills"]["bytes"] += b

agents_dir = Path(os.environ["AGENTS_DIR"])
if agents_dir.is_dir():
    for entry in sorted(agents_dir.iterdir()):
        if entry.is_file() and entry.suffix == ".md":
            raw = entry.read_text(encoding="utf-8", errors="replace")
            fm = parse_frontmatter(raw)
            b = meta_bytes(fm.get("name") or entry.stem, str(entry), fm.get("description", ""))
            cust_breakdown["agents"]["count"] += 1
            cust_breakdown["agents"]["bytes"] += b
        elif entry.is_dir():
            md_candidates = sorted(entry.glob("*.md"))
            if md_candidates:
                raw = md_candidates[0].read_text(encoding="utf-8", errors="replace")
                fm = parse_frontmatter(raw)
                desc = fm.get("description", "")
            else:
                desc = ""
            b = meta_bytes(entry.name, str(entry), desc)
            cust_breakdown["agents"]["count"] += 1
            cust_breakdown["agents"]["bytes"] += b

wf_seen: set[str] = set()
for wf_env in ("WORKFLOWS_DIR", "GLOBAL_WORKFLOWS_DIR"):
    wdir = Path(os.environ[wf_env])
    if not wdir.is_dir():
        continue
    for md in sorted(wdir.glob("*.md")):
        if not md.is_file():
            continue
        rp = str(md.resolve())
        if rp in wf_seen:
            continue
        wf_seen.add(rp)
        raw = md.read_text(encoding="utf-8", errors="replace")
        fm = parse_frontmatter(raw)
        b = meta_bytes(fm.get("name") or md.stem, str(md), fm.get("description", ""))
        cust_breakdown["workflows"]["count"] += 1
        cust_breakdown["workflows"]["bytes"] += b

mcp_servers_seen: set[str] = set()
for mcp_env in ("MCP_CFG_JSON", "MCP_AGY_JSON"):
    mp = Path(os.environ[mcp_env])
    if not mp.is_file():
        continue
    try:
        data = json.loads(mp.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        continue
    servers = data.get("mcpServers") if isinstance(data, dict) else None
    if isinstance(servers, dict):
        for sname in sorted(servers.keys()):
            sconf = servers.get(sname)
            if isinstance(sconf, dict) and sconf.get("eager") is True:
                if sname not in cust_breakdown["mcp_servers"]["eager_servers"]:
                    cust_breakdown["mcp_servers"]["eager_servers"].append(str(sname))
            if sname not in mcp_servers_seen:
                mcp_servers_seen.add(sname)
                b = meta_bytes(str(sname), str(mp), "mcp_server")
                cust_breakdown["mcp_servers"]["count"] += 1
                cust_breakdown["mcp_servers"]["bytes"] += b

cust_total_bytes = 0
for cat, info in cust_breakdown.items():
    info["tokens_est"] = est_tokens(int(info["bytes"]))
    cust_total_bytes += int(info["bytes"])
cust_tokens_est = est_tokens(cust_total_bytes)

if cust_tokens_est > token_limit:
    cust_budget_status = "FAIL"
elif cust_tokens_est > token_warn_limit:
    cust_budget_status = "WARN"
else:
    cust_budget_status = "PASS"

if "FAIL" in (rules_budget_status, cust_budget_status):
    check9_status = "FAIL"
elif "WARN" in (rules_budget_status, cust_budget_status):
    check9_status = "WARN"
else:
    check9_status = "PASS"

out = {
    "rules_shallow_scan": {
        "status": check7_status,
        "scanned_dirs": scanned_dirs,
        "orphan_subdir_rules": orphan_rules,
        "manifest_errors": rules_json_errors,
        "frontmatter_errors": rule_frontmatter_errors,
    },
    "skill_md_limits": {
        "status": check8_status,
        "warn_bytes_limit": warn_bytes,
        "fail_bytes_limit": fail_bytes,
        "fail_lines_limit": fail_lines,
        "user_skills_checked": len(user_skill_files),
        "warn_skills": skill_warn,
        "fail_skills": skill_fail,
        "frontmatter_errors": skill_fm_errors,
        "frontmatter_warnings": skill_fm_warnings,
        "upstream_info": {
            "spec": "agentskills.io/specification#progressive-disclosure",
            "info_lines_limit": info_lines,
            "info_tokens_limit": info_tokens,
            "info_skills": skill_info,
        },
        "plugin_skills_info": {
            "warn_count": plugin_warn_count,
            "fail_count": plugin_fail_count,
            "fail_samples": plugin_fail_list[:10],
        },
    },
    "token_budgets_20k": {
        "status": check9_status,
        "limit_tokens": token_limit,
        "warn_threshold_tokens": token_warn_limit,
        "estimator": "ceil(bytes / 4)",
        "rules_block": {
            "status": rules_budget_status,
            "files_count": len(rules_items),
            "bytes": rules_total_bytes,
            "tokens_est": rules_tokens_est,
            "limit_tokens": token_limit,
        },
        "customizations_block": {
            "status": cust_budget_status,
            "bytes": cust_total_bytes,
            "tokens_est": cust_tokens_est,
            "limit_tokens": token_limit,
            "breakdown": cust_breakdown,
        },
    },
}
print(json.dumps(out, ensure_ascii=False))
PYEOF
)"

CHECK7_STATUS="$(printf '%s' "$WAVE5_JSON" | python3 -c 'import json,sys; print(json.load(sys.stdin)["rules_shallow_scan"]["status"])')"
CHECK8_STATUS="$(printf '%s' "$WAVE5_JSON" | python3 -c 'import json,sys; print(json.load(sys.stdin)["skill_md_limits"]["status"])')"
CHECK9_STATUS="$(printf '%s' "$WAVE5_JSON" | python3 -c 'import json,sys; print(json.load(sys.stdin)["token_budgets_20k"]["status"])')"

if [[ "$CHECK7_STATUS" == "FAIL" || "$CHECK8_STATUS" == "FAIL" || "$CHECK9_STATUS" == "FAIL" ]]; then
  mark_fail
fi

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
    APP_DESKTOP_STATUS WAVE5_JSON \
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

wave5 = json.loads(os.environ.get("WAVE5_JSON", "{}"))
for k, v in wave5.items():
    payload["checks"][k] = v

print(json.dumps(payload, indent=2, ensure_ascii=False))
PYEOF
  exit "$EXIT_CODE"
fi

echo "=== Antigravity Drift Check (Read-Only) ==="
echo ""
echo "[1/9] Repositorios Git: ${CHECK1_STATUS}"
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
echo "[2/9] Ausencia de paths hardcoded em hooks_dispatcher.py: ${CHECK2_STATUS}"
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
echo "[3/9] Orcamento always_on (<= ${BUDGET_LIMIT} bytes): ${CHECK3_STATUS}"
echo "  - Repo Core bytes:         ${CORE_BYTES}"
echo "  - Repo Enhancements bytes: ${ENH_BYTES}"
echo "  - Repo Total bytes:        ${TOTAL_BYTES} / ${BUDGET_LIMIT}"
echo "  - Runtime Core bytes:      ${RUNTIME_CORE_BYTES}"
echo "  - Runtime Enh bytes:       ${RUNTIME_ENH_BYTES}"
echo "  - Runtime Total bytes:     ${RUNTIME_TOTAL_BYTES} / ${BUDGET_LIMIT}"
echo "  - guardrails-safety sync:  ${RUNTIME_GUARDRAILS_SYNCED}"

echo ""
echo "[4/9] Hooks JSON, contrato context-mode, rtk e wrappers bin: ${CHECK4_STATUS}"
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
echo "[5/9] Symlinks quebrados em ~/.gemini/config/skills/: ${CHECK5_STATUS}"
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
echo "[6/9] Paridade de superficies (surface_parity): ${CHECK6_STATUS}"
echo "  - CLI agy: available=${AGY_AVAILABLE} path=${AGY_BIN_PATH:-none}"
echo "  - mcp_config (${MCP_AGY_JSON}): exists=${MCP_AGY_EXISTS} valid_json=${MCP_AGY_VALID}"
echo "  - mcp_config (${MCP_CFG_JSON}): exists=${MCP_CFG_EXISTS} valid_json=${MCP_CFG_VALID}"
echo "  - ceh_core.api (repo: ${CEH_CORE_API}): exists=${CEH_CORE_API_EXISTS}"
echo "  - ceh_core.api (runtime: ${RUNTIME_CEH_CORE_API}): exists=${RUNTIME_CEH_CORE_API_EXISTS}"
echo "  - APP Desktop 2.0: app_desktop_status=${APP_DESKTOP_STATUS}"

export WAVE5_JSON
python3 - <<'PYEOF'
import json
import os

w = json.loads(os.environ["WAVE5_JSON"])
c7 = w["rules_shallow_scan"]
print("")
print(f"[7/9] Varredura rasa de .agents/rules/: {c7['status']}")
print(f"  - Diretorios verificados: {len(c7['scanned_dirs'])}")
if c7["orphan_subdir_rules"]:
    print(f"  - Regras em subdiretorio fora de rules.json ({len(c7['orphan_subdir_rules'])}):")
    for item in c7["orphan_subdir_rules"]:
        print(f"    * {item['file']}")
else:
    print("  - Nenhum *.md orfao em subdiretorios de rules/")
for err in c7["manifest_errors"]:
    print(f"  - Erro de manifest: {err}")
fm_rule_errors = c7.get("frontmatter_errors") or []
if fm_rule_errors:
    print(f"  - Erros de frontmatter ({len(fm_rule_errors)}):")
    for item in fm_rule_errors:
        print(f"    * {item['file']} ({item['reason']})")

c8 = w["skill_md_limits"]
print("")
print(f"[8/9] Limites de SKILL.md (WARN>{c8['warn_bytes_limit']}B / FAIL>{c8['fail_bytes_limit']}B ou >{c8['fail_lines_limit']}L): {c8['status']}")
print(f"  - User skills verificadas: {c8['user_skills_checked']}")
if c8["fail_skills"]:
    print(f"  - FAIL ({len(c8['fail_skills'])}):")
    for item in c8["fail_skills"]:
        print(f"    * {item['path']} ({item['bytes']} B, {item['lines']} L, {','.join(item['reasons'])})")
if c8["warn_skills"]:
    print(f"  - WARN ({len(c8['warn_skills'])}):")
    for item in c8["warn_skills"]:
        print(f"    * {item['path']} ({item['bytes']} B, {item['lines']} L)")
fm_skill_errors = c8.get("frontmatter_errors") or []
if fm_skill_errors:
    print(f"  - Erros de frontmatter ({len(fm_skill_errors)}):")
    for item in fm_skill_errors:
        print(f"    * {item['path']} ({','.join(item['reasons'])})")
if not c8["fail_skills"] and not c8["warn_skills"] and not fm_skill_errors:
    print("  - Todas as user skills dentro do teto preventivo")
fm_skill_warnings = c8.get("frontmatter_warnings") or []
if fm_skill_warnings:
    print(f"  - Alertas de frontmatter (informativo, nao-bloqueante): {len(fm_skill_warnings)}")
ui = c8.get("upstream_info") or {}
info_skills = ui.get("info_skills") or []
if info_skills:
    print(f"  - Upstream INFO (>{ui.get('info_lines_limit')}L ou >{ui.get('info_tokens_limit')} tokens est., nao-bloqueante): {len(info_skills)}")
    for item in info_skills:
        print(f"    * {item['path']} ({item['bytes']} B, {item['lines']} L, ~{item['tokens_est']} tokens, {','.join(item['reasons'])})")
pi = c8["plugin_skills_info"]
print(f"  - Plugins (informativo): warn={pi['warn_count']} fail={pi['fail_count']}")

c9 = w["token_budgets_20k"]
rb = c9["rules_block"]
cb = c9["customizations_block"]
print("")
print(f"[9/9] Orcamentos separados de 20K tokens ({c9['estimator']}): {c9['status']}")
print(f"  - Bloco Rules:          {rb['bytes']} B (~{rb['tokens_est']} / {rb['limit_tokens']} tokens, {rb['files_count']} arq, {rb['status']})")
print(f"  - Bloco Customizations: {cb['bytes']} B (~{cb['tokens_est']} / {cb['limit_tokens']} tokens, {cb['status']})")
for cat, info in cb["breakdown"].items():
    extra = ""
    if cat == "mcp_servers" and info.get("eager_servers"):
        extra = f" [eager: {','.join(info['eager_servers'])}]"
    print(f"    * {cat}: {info['count']} itens, {info['bytes']} B (~{info['tokens_est']} tokens){extra}")
PYEOF

echo ""
echo "Resultado geral: ${OVERALL_STATUS} (exit ${EXIT_CODE})"
exit "$EXIT_CODE"
