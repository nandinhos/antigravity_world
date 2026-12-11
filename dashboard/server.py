#!/usr/bin/env python3
"""Dashboard Operacional CEH — Servidor local zero-dependencias e CLI."""

from __future__ import annotations

import argparse
import datetime
import functools
import json
import os
import re
import subprocess
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

STAGES = (
    "INSPECT",
    "REQUIREMENTS",
    "IMPACT",
    "PLAN",
    "IMPLEMENT",
    "TEST",
    "REVIEW",
    "AUDIT",
)
RISK_LEVELS = ("LOW", "MEDIUM", "HIGH")
TASK_STATUSES = ("fila", "ativo", "review", "concluido")
TASK_TYPES = ("feat", "bug", "test", "refactor", "epic", "chore")

PROCESS_PATTERN = re.compile(
    r"(artisan test|pest|phpunit|pytest|npm test|pnpm test|yarn test|cargo test|go test|safety-gate|diff-audit|test-runner)"
)
EXPERIENCE_HEADING_PATTERN = re.compile(r"^###\s+`([^`]+)`\s+[—–-]\s+(.+)$")
EXPERIENCE_TABLE_PATTERN = re.compile(r"^\|\s*\*\*([^*]+)\*\*\s*\|\s*([^|]+)\|")


def utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_git(
    project_dir: Path,
    args: list[str],
    timeout: float = 3.0,
    strip_output: bool = True,
) -> tuple[int, str]:
    try:
        res = subprocess.run(
            ["git", "-C", str(project_dir), *args],
            shell=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = res.stdout.strip() if strip_output else res.stdout.rstrip("\r\n")
        return res.returncode, out
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def detect_environment(branch: str) -> dict[str, str]:
    b = (branch or "").strip().lower()
    if b in {"main", "master", "production", "prod"}:
        return {"name": "PRODUCAO", "gate": "DENY", "tone": "red"}
    if b in {"staging", "homolog", "homologacao", "hml", "uat"} or b.startswith("staging/"):
        return {"name": "HOMOLOGACAO", "gate": "ASK (2 Alertas)", "tone": "orange"}
    return {"name": "DEV", "gate": "ALLOW", "tone": "green"}


def resolve_project_dir(
    requested: str | None,
    projects_dir: Path,
    default_project: Path,
) -> Path:
    projects_root = projects_dir.resolve()
    default_resolved = default_project.resolve()
    if not requested or requested.strip() == "":
        return default_resolved

    raw = requested.strip()
    if "\x00" in raw:
        raise ValueError("Caminho de projeto invalido.")

    cand_path = Path(raw)
    candidate = cand_path.resolve() if cand_path.is_absolute() else (projects_root / cand_path).resolve()

    allowed = False
    if candidate == default_resolved:
        allowed = True
    else:
        try:
            candidate.relative_to(projects_root)
            allowed = True
        except ValueError:
            allowed = False

    if not allowed:
        raise PermissionError("Projeto fora do diretorio permitido.")
    if not candidate.is_dir() or not (candidate / ".git").exists():
        raise FileNotFoundError("Diretorio Git nao encontrado.")
    return candidate


def list_git_projects(projects_dir: Path, default_project: Path) -> list[dict[str, Any]]:
    projects_root = projects_dir.resolve()
    default_resolved = default_project.resolve()
    seen: set[Path] = set()
    items: list[dict[str, Any]] = []

    def add_entry(path: Path) -> None:
        resolved = path.resolve()
        if resolved in seen or not (resolved / ".git").exists():
            return
        seen.add(resolved)
        items.append(
            {
                "name": resolved.name,
                "path": str(resolved),
                "has_ceh_state": (resolved / ".ceh" / "feature-state.json").is_file(),
                "is_default": resolved == default_resolved,
            }
        )

    add_entry(default_resolved)
    if projects_root.is_dir():
        for entry in sorted(projects_root.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_dir() and not entry.name.startswith("."):
                add_entry(entry)
    return items


def parse_git_info(project_dir: Path) -> dict[str, Any]:
    _, branch = run_git(project_dir, ["rev-parse", "--abbrev-ref", "HEAD"])
    _, head_sha = run_git(project_dir, ["rev-parse", "--short", "HEAD"])
    _, head_full = run_git(project_dir, ["rev-parse", "HEAD"])
    _, status_raw = run_git(
        project_dir,
        ["status", "--porcelain", "--", ":(top)", ":(top,exclude).ceh/"],
        strip_output=False,
    )
    _, diff_stat = run_git(project_dir, ["diff", "--stat"])
    _, log_raw = run_git(project_dir, ["log", "-n", "8", "--pretty=format:%h%x1f%s%x1f%cr"])

    status_files: list[dict[str, str]] = []
    if status_raw:
        for line in status_raw.splitlines():
            if len(line) >= 3:
                status_files.append({"code": line[:2].strip() or "??", "path": line[3:].strip()})

    recent_commits: list[dict[str, str]] = []
    if log_raw:
        for line in log_raw.splitlines():
            parts = line.split("\x1f")
            if len(parts) == 3:
                recent_commits.append({"sha": parts[0], "subject": parts[1], "when": parts[2]})

    return {
        "branch": branch or "sem-branch",
        "head_sha": head_sha or "-",
        "head_full": head_full or "",
        "environment": detect_environment(branch),
        "worktree_clean": len(status_files) == 0,
        "dirty_count": len(status_files),
        "status_files": status_files[:40],
        "diff_stat": diff_stat or "Sem diferencas no working tree.",
        "recent_commits": recent_commits,
    }


def read_ci_certificate(project_dir: Path, head_full: str, worktree_clean: bool) -> dict[str, Any]:
    cert_path = project_dir / ".ceh" / "last-ci-run.json"
    if not cert_path.is_file():
        return {
            "exists": False,
            "status": "AUSENTE",
            "exit_code": None,
            "command": None,
            "commit_hash": None,
            "timestamp": None,
            "canonical_verified": False,
            "matches_head": False,
            "pre_push_gate": "BLOQUEADO",
            "reason": "Nenhum certificado .ceh/last-ci-run.json encontrado.",
        }

    try:
        data = json.loads(cert_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {
            "exists": True,
            "status": "INVALIDO",
            "exit_code": None,
            "command": None,
            "commit_hash": None,
            "timestamp": None,
            "canonical_verified": False,
            "matches_head": False,
            "pre_push_gate": "BLOQUEADO",
            "reason": "Certificado .ceh/last-ci-run.json corrompido.",
        }

    cert_hash = str(data.get("commit_hash") or "")
    status = str(data.get("status") or "UNKNOWN")
    canonical = bool(data.get("canonical_verified", False))
    matches_head = bool(head_full and cert_hash == head_full and worktree_clean)
    released = status == "PASS" and canonical and matches_head

    if released:
        reason = "Suite canonica PASS no mesmo HEAD com worktree limpo."
    elif status != "PASS":
        reason = f"Ultimo status registrado: {status}."
    elif not worktree_clean:
        reason = "Worktree possui alteracoes nao commitadas."
    else:
        reason = "Certificado pertence a outro commit hash."

    return {
        "exists": True,
        "status": status,
        "exit_code": data.get("exit_code"),
        "command": data.get("command"),
        "commit_hash": cert_hash,
        "timestamp": data.get("timestamp"),
        "canonical_verified": canonical,
        "matches_head": matches_head,
        "pre_push_gate": "LIBERADO" if released else "BLOQUEADO",
        "reason": reason,
    }


def read_latest_telemetry(enhancements_dir: Path) -> dict[str, Any]:
    runs_dir = enhancements_dir / "telemetry" / "runs"
    if not runs_dir.is_dir():
        return {
            "available": False,
            "file_name": None,
            "total": 0,
            "allow": 0,
            "deny": 0,
            "overwrite": 0,
            "avg_latency_ms": 0.0,
            "events": [],
        }

    files = sorted(runs_dir.glob("*.jsonl"), key=lambda p: (p.name, p.stat().st_mtime))
    if not files:
        return {
            "available": False,
            "file_name": None,
            "total": 0,
            "allow": 0,
            "deny": 0,
            "overwrite": 0,
            "avg_latency_ms": 0.0,
            "events": [],
        }

    latest = files[-1]
    events: list[dict[str, Any]] = []
    allow_count = 0
    deny_count = 0
    overwrite_count = 0
    latencies: list[float] = []

    try:
        lines = latest.read_text(encoding="utf-8").splitlines()
    except OSError:
        lines = []

    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue
        decision = str(ev.get("decision") or "").lower()
        if decision == "allow":
            allow_count += 1
        elif decision == "deny":
            deny_count += 1
        elif "overwrite" in decision:
            overwrite_count += 1
        lat = ev.get("latency_ms")
        if isinstance(lat, (int, float)):
            latencies.append(float(lat))
        events.append(
            {
                "ts": str(ev.get("ts") or ""),
                "terminal": str(ev.get("terminal") or ""),
                "tool": str(ev.get("tool") or ""),
                "decision": decision or "unknown",
                "latency_ms": round(float(lat), 2) if isinstance(lat, (int, float)) else None,
                "stage": str(ev.get("stage") or ""),
                "rule": ev.get("rule"),
            }
        )

    avg_lat = round(sum(latencies) / len(latencies), 2) if latencies else 0.0
    return {
        "available": True,
        "file_name": latest.name,
        "total": len(events),
        "allow": allow_count,
        "deny": deny_count,
        "overwrite": overwrite_count,
        "avg_latency_ms": avg_lat,
        "events": list(reversed(events[-15:])),
    }


def read_experience_memory(enhancements_dir: Path) -> dict[str, Any]:
    exp_path = enhancements_dir / "EXPERIENCE.md"
    if not exp_path.is_file():
        return {"available": False, "count": 0, "entries": []}

    entries: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    try:
        lines = exp_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        lines = []

    for line in lines:
        m = EXPERIENCE_HEADING_PATTERN.match(line.strip())
        if m:
            entry_id = m.group(1).strip()
            title = m.group(2).strip()
            if entry_id not in seen_ids:
                seen_ids.add(entry_id)
                entries.append({"id": entry_id, "title": title})
            continue
        t = EXPERIENCE_TABLE_PATTERN.match(line.strip())
        if t:
            entry_id = t.group(1).strip()
            comp = t.group(2).strip().replace("`", "")
            if entry_id not in seen_ids:
                seen_ids.add(entry_id)
                entries.append({"id": entry_id, "title": comp})

    return {"available": True, "count": len(entries), "entries": entries}


def resolve_core_dir(projects_dir: Path) -> Path:
    canonical = projects_dir / "antigravity-clearer-engineering-harness"
    if canonical.is_dir():
        return canonical
    return projects_dir / "clearer-engineering-harness"


def measure_always_on_budget(core_dir: Path, enhancements_dir: Path) -> dict[str, Any]:
    core_rules = core_dir / "clearer-engineering" / "rules"
    if not core_rules.is_dir():
        core_rules = Path.home() / ".gemini" / "config" / "plugins" / "clearer-engineering" / "rules"

    enh_rules = enhancements_dir / "rules"
    if not enh_rules.is_dir():
        enh_rules = Path.home() / ".gemini" / "config" / "rules"

    def is_always_on_rule(md_path: Path) -> bool:
        try:
            lines = md_path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return False
        if not lines or lines[0].strip() != "---":
            return True
        for line in lines[1:]:
            stripped = line.strip()
            if stripped == "---":
                break
            if stripped.startswith("trigger:"):
                val = stripped.split(":", 1)[1].strip().strip("\"'")
                return val == "" or val == "always_on"
        return True

    def sum_md(folder: Path) -> int:
        if not folder.is_dir():
            return 0
        return sum(
            p.stat().st_size
            for p in folder.glob("*.md")
            if p.is_file() and is_always_on_rule(p)
        )

    core_bytes = sum_md(core_rules)
    enh_bytes = sum_md(enh_rules)
    total_bytes = core_bytes + enh_bytes
    limit_bytes = 22000

    hooks_file = Path.home() / ".gemini" / "config" / "hooks.json"
    hooks_ok = False
    if hooks_file.is_file():
        try:
            json.loads(hooks_file.read_text(encoding="utf-8"))
            hooks_ok = True
        except (OSError, json.JSONDecodeError):
            hooks_ok = False

    return {
        "core_bytes": core_bytes,
        "enhancements_bytes": enh_bytes,
        "total_bytes": total_bytes,
        "limit_bytes": limit_bytes,
        "within_budget": total_bytes <= limit_bytes,
        "hooks_active": hooks_ok,
    }


def read_active_processes() -> list[dict[str, str]]:
    try:
        res = subprocess.run(
            ["ps", "-u", str(os.getuid()), "-o", "pid=,etime=,args="],
            shell=False,
            capture_output=True,
            text=True,
            timeout=2.0,
        )
    except (OSError, subprocess.SubprocessError):
        return []

    if res.returncode != 0:
        return []

    procs: list[dict[str, str]] = []
    my_pid = str(os.getpid())
    for line in res.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 2)
        if len(parts) < 3:
            continue
        pid, etime, cmd = parts
        if pid == my_pid or "dashboard/server.py" in cmd:
            continue
        if PROCESS_PATTERN.search(cmd):
            procs.append({"pid": pid, "etime": etime, "command": cmd[:80]})
    return procs[:8]


def default_feature_state(project_dir: Path, git_info: dict[str, Any]) -> dict[str, Any]:
    branch = git_info.get("branch") or "dev"
    feature_label = f"{project_dir.name} ({branch})"
    has_dirty = git_info.get("dirty_count", 0) > 0
    return {
        "feature_name": feature_label,
        "stage": "IMPLEMENT" if has_dirty else "INSPECT",
        "risk_dial": "MEDIUM",
        "auto_detected": True,
        "updated_at": utc_now_iso(),
        "tasks": [
            {
                "id": "T-1",
                "type": "feat",
                "num": 1,
                "title": "Mapear contexto e contratos (Inspect & Plan)",
                "status": "concluido" if has_dirty else "ativo",
                "owner": "ceh-investigator",
            },
            {
                "id": "T-2",
                "type": "feat",
                "num": 2,
                "title": "Implementar alteracao cirurgica no escopo",
                "status": "ativo" if has_dirty else "fila",
                "owner": "ceh-implementer",
            },
            {
                "id": "T-3",
                "type": "test",
                "num": 3,
                "title": "Executar suite canonica + diff-audit",
                "status": "fila",
                "owner": "ceh-test-engineer",
            },
        ],
        "tracks": {
            "investigate_plan": {
                "owner": "ceh-investigator · ceh-architect",
                "status": "concluido" if has_dirty else "em_andamento",
                "summary": f"Branch {branch} · {git_info.get('dirty_count', 0)} arquivo(s) no worktree",
            },
            "implement_verify": {
                "owner": "ceh-implementer · ceh-test-engineer",
                "status": "em_andamento" if has_dirty else "aguardando",
                "summary": "Ciclo ativo sobre escopo delimitado",
            },
            "review_audit": {
                "owner": "ceh-reviewer · ceh-evidence-auditor",
                "status": "aguardando",
                "summary": "Aguardando certificado CI e Review Gate",
            },
        },
        "review_history": [],
        "lessons": [],
    }


def load_feature_state(project_dir: Path, git_info: dict[str, Any]) -> dict[str, Any]:
    state_path = project_dir / ".ceh" / "feature-state.json"
    if not state_path.is_file():
        return default_feature_state(project_dir, git_info)
    try:
        loaded = json.loads(state_path.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            return default_feature_state(project_dir, git_info)
        base = default_feature_state(project_dir, git_info)
        base.update(loaded)
        base["auto_detected"] = False
        return base
    except (OSError, json.JSONDecodeError):
        return default_feature_state(project_dir, git_info)


def save_feature_state(project_dir: Path, state: dict[str, Any]) -> dict[str, Any]:
    ceh_dir = project_dir / ".ceh"
    ceh_dir.mkdir(parents=True, exist_ok=True)
    state["auto_detected"] = False
    state["updated_at"] = utc_now_iso()
    target = ceh_dir / "feature-state.json"
    tmp = ceh_dir / "feature-state.json.tmp"
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    return state


def apply_feature_patch(
    project_dir: Path,
    payload: dict[str, Any],
    git_info: dict[str, Any],
) -> dict[str, Any]:
    current = load_feature_state(project_dir, git_info)

    if "feature_name" in payload and isinstance(payload["feature_name"], str):
        name = payload["feature_name"].strip()
        if name:
            current["feature_name"] = name[:120]

    if "stage" in payload and payload["stage"] in STAGES:
        current["stage"] = payload["stage"]

    if "risk_dial" in payload and payload["risk_dial"] in RISK_LEVELS:
        current["risk_dial"] = payload["risk_dial"]

    if "tasks" in payload and isinstance(payload["tasks"], list):
        clean_tasks: list[dict[str, Any]] = []
        for idx, t in enumerate(payload["tasks"][:30]):
            if not isinstance(t, dict):
                continue
            t_type = t.get("type") if t.get("type") in TASK_TYPES else "feat"
            t_status = t.get("status") if t.get("status") in TASK_STATUSES else "fila"
            t_title = str(t.get("title") or "").strip()[:120]
            if not t_title:
                continue
            clean_tasks.append(
                {
                    "id": str(t.get("id") or f"T-{idx + 1}"),
                    "type": t_type,
                    "num": int(t.get("num") or (idx + 1)),
                    "title": t_title,
                    "status": t_status,
                    "owner": str(t.get("owner") or "ceh-implementer")[:50],
                }
            )
        current["tasks"] = clean_tasks

    if "add_task" in payload and isinstance(payload["add_task"], dict):
        at = payload["add_task"]
        title = str(at.get("title") or "").strip()[:120]
        if title:
            tasks = list(current.get("tasks") or [])
            next_num = max([int(x.get("num") or 0) for x in tasks] + [0]) + 1
            tasks.append(
                {
                    "id": f"T-{next_num}",
                    "type": at.get("type") if at.get("type") in TASK_TYPES else "feat",
                    "num": next_num,
                    "title": title,
                    "status": at.get("status") if at.get("status") in TASK_STATUSES else "fila",
                    "owner": str(at.get("owner") or "ceh-implementer")[:50],
                }
            )
            current["tasks"] = tasks

    if "add_lesson" in payload and isinstance(payload["add_lesson"], str):
        text = payload["add_lesson"].strip()[:240]
        if text:
            lessons = list(current.get("lessons") or [])
            lessons.append({"ts": utc_now_iso(), "text": text})
            current["lessons"] = lessons[-30:]

    if "tracks" in payload and isinstance(payload["tracks"], dict):
        tracks = dict(current.get("tracks") or {})
        for key in ("investigate_plan", "implement_verify", "review_audit"):
            if key in payload["tracks"] and isinstance(payload["tracks"][key], dict):
                tr = payload["tracks"][key]
                existing = dict(tracks.get(key) or {})
                if "status" in tr:
                    existing["status"] = str(tr["status"])[:30]
                if "summary" in tr:
                    existing["summary"] = str(tr["summary"])[:140]
                if "owner" in tr:
                    existing["owner"] = str(tr["owner"])[:60]
                tracks[key] = existing
        current["tracks"] = tracks

    return save_feature_state(project_dir, current)


def apply_gate_decision(
    project_dir: Path,
    payload: dict[str, Any],
    git_info: dict[str, Any],
) -> dict[str, Any]:
    current = load_feature_state(project_dir, git_info)
    action = payload.get("action")
    note = str(payload.get("note") or "").strip()[:240]
    task_id = payload.get("task_id")

    tasks = list(current.get("tasks") or [])
    history = list(current.get("review_history") or [])
    lessons = list(current.get("lessons") or [])

    if action == "approve":
        changed = False
        for t in tasks:
            if task_id and t.get("id") == task_id:
                t["status"] = "concluido"
                changed = True
            elif not task_id and t.get("status") == "review":
                t["status"] = "concluido"
                changed = True
        if not changed and tasks:
            for t in tasks:
                if t.get("status") == "ativo":
                    t["status"] = "concluido"
                    break
        current["stage"] = "AUDIT"
        history.append(
            {
                "ts": utc_now_iso(),
                "decision": "approved",
                "task_id": task_id or "batch",
                "note": note or "Aprovado no Review Gate humano.",
            }
        )
        if note:
            lessons.append({"ts": utc_now_iso(), "text": f"[Gate Aprovado] {note}"})

    elif action == "reject":
        returned = False
        for t in tasks:
            if (task_id and t.get("id") == task_id) or (not task_id and t.get("status") == "review"):
                t["status"] = "fila"
                returned = True
                if task_id:
                    break
        if not returned:
            next_num = max([int(x.get("num") or 0) for x in tasks] + [0]) + 1
            tasks.insert(
                0,
                {
                    "id": f"T-{next_num}",
                    "type": "bug",
                    "num": next_num,
                    "title": f"Self-Healing: {note or 'Corrigir pendencia do Review Gate'}",
                    "status": "fila",
                    "owner": "ceh-implementer",
                },
            )
        current["stage"] = "IMPLEMENT"
        history.append(
            {
                "ts": utc_now_iso(),
                "decision": "rejected",
                "task_id": task_id or "self-healing",
                "note": note or "Devolvido para correcao (Self-Healing).",
            }
        )
        lessons.append(
            {
                "ts": utc_now_iso(),
                "text": f"[Self-Healing] {note or 'Falha no Review Gate convertida em nova tarefa.'}",
            }
        )
    else:
        raise ValueError("Acao de gate invalida (use 'approve' ou 'reject').")

    current["tasks"] = tasks[:30]
    current["review_history"] = history[-25:]
    current["lessons"] = lessons[-30:]
    return save_feature_state(project_dir, current)


def collect_dashboard_state(
    project_dir: Path,
    projects_dir: Path,
    enhancements_dir: Path,
    core_dir: Path,
) -> dict[str, Any]:
    git_info = parse_git_info(project_dir)
    ci_cert = read_ci_certificate(project_dir, git_info["head_full"], git_info["worktree_clean"])
    telemetry = read_latest_telemetry(enhancements_dir)
    experience = read_experience_memory(enhancements_dir)
    budget = measure_always_on_budget(core_dir, enhancements_dir)
    processes = read_active_processes()
    feature = load_feature_state(project_dir, git_info)

    return {
        "timestamp": utc_now_iso(),
        "project": {
            "name": project_dir.name,
            "path": str(project_dir),
        },
        "git": git_info,
        "ci_certificate": ci_cert,
        "telemetry": telemetry,
        "experience": experience,
        "budget": budget,
        "processes": processes,
        "feature": feature,
        "stages": list(STAGES),
    }


class DashboardHandler(BaseHTTPRequestHandler):
    server_version = "CEHDashboard/1.0"

    def __init__(
        self,
        *args: Any,
        projects_dir: Path,
        default_project: Path,
        enhancements_dir: Path,
        core_dir: Path,
        html_path: Path,
        **kwargs: Any,
    ) -> None:
        self.projects_dir = projects_dir
        self.default_project = default_project
        self.enhancements_dir = enhancements_dir
        self.core_dir = core_dir
        self.html_path = html_path
        super().__init__(*args, **kwargs)

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, status: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length_str = self.headers.get("Content-Length") or "0"
        try:
            length = int(length_str)
        except ValueError as exc:
            raise ValueError("Content-Length invalido.") from exc
        if length <= 0 or length > 262_144:
            raise ValueError("Payload ausente ou maior que 256 KB.")
        raw = self.rfile.read(length)
        parsed = json.loads(raw.decode("utf-8"))
        if not isinstance(parsed, dict):
            raise ValueError("JSON deve ser um objeto.")
        return parsed

    def _resolve_query_project(self, query: dict[str, list[str]]) -> Path:
        req = query.get("project", [None])[0]
        return resolve_project_dir(req, self.projects_dir, self.default_project)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)

        if parsed.path in {"/", "/index.html"}:
            try:
                html = self.html_path.read_bytes()
            except OSError:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "index.html nao encontrado."})
                return
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html)
            return

        if parsed.path == "/api/projects":
            self._send_json(
                HTTPStatus.OK,
                {"projects": list_git_projects(self.projects_dir, self.default_project)},
            )
            return

        if parsed.path == "/api/state":
            try:
                proj = self._resolve_query_project(query)
                payload = collect_dashboard_state(
                    proj, self.projects_dir, self.enhancements_dir, self.core_dir
                )
                self._send_json(HTTPStatus.OK, payload)
            except PermissionError as exc:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
            except FileNotFoundError as exc:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint nao encontrado."})

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)

        try:
            proj = self._resolve_query_project(query)
            body = self._read_json_body()
            git_info = parse_git_info(proj)
            if parsed.path == "/api/feature":
                updated = apply_feature_patch(proj, body, git_info)
                self._send_json(HTTPStatus.OK, {"feature": updated})
                return
            if parsed.path == "/api/gate":
                updated = apply_gate_decision(proj, body, git_info)
                self._send_json(HTTPStatus.OK, {"feature": updated})
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint nao encontrado."})
        except PermissionError as exc:
            self._send_json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
        except FileNotFoundError as exc:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})


def build_parser(default_projects_dir: Path, default_project: Path) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Dashboard Operacional CEH")
    sub = parser.add_subparsers(dest="cmd")

    serve_p = sub.add_parser("serve", help="Inicia o servidor HTTP local do dashboard")
    serve_p.add_argument("--host", default="127.0.0.1")
    serve_p.add_argument("--port", type=int, default=8766)
    serve_p.add_argument("--projects-dir", default=str(default_projects_dir))
    serve_p.add_argument("--project", default=str(default_project))

    upd_p = sub.add_parser("update", help="Atualiza feature-state.json pelo terminal")
    upd_p.add_argument("--project", default=str(default_project))
    upd_p.add_argument("--feature", default=None)
    upd_p.add_argument("--stage", choices=STAGES, default=None)
    upd_p.add_argument("--risk", choices=RISK_LEVELS, default=None)

    task_p = sub.add_parser("add-task", help="Adiciona uma tarefa em feature-state.json")
    task_p.add_argument("--project", default=str(default_project))
    task_p.add_argument("--type", choices=TASK_TYPES, default="feat")
    task_p.add_argument("--title", required=True)
    task_p.add_argument("--status", choices=TASK_STATUSES, default="fila")
    task_p.add_argument("--owner", default="ceh-implementer")

    les_p = sub.add_parser("add-lesson", help="Registra uma licao em feature-state.json")
    les_p.add_argument("--project", default=str(default_project))
    les_p.add_argument("--text", required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    default_projects_dir = Path(
        os.environ.get("ANTIGRAVITY_PROJECTS_DIR", str(Path.home() / "projects"))
    )
    parser = build_parser(default_projects_dir, repo_root)

    # Permite chamar python3 dashboard/server.py --port 8766 sem escrever "serve"
    import sys

    raw_args = list(sys.argv[1:] if argv is None else argv)
    if not raw_args or raw_args[0].startswith("-"):
        raw_args = ["serve", *raw_args]
    args = parser.parse_args(raw_args)

    if args.cmd == "serve":
        projects_dir = Path(args.projects_dir).resolve()
        default_project = Path(args.project).resolve()
        enhancements_dir = projects_dir / "antigravity-harness-enhancements"
        core_dir = resolve_core_dir(projects_dir)
        html_path = Path(__file__).resolve().parent / "index.html"

        handler_cls = functools.partial(
            DashboardHandler,
            projects_dir=projects_dir,
            default_project=default_project,
            enhancements_dir=enhancements_dir,
            core_dir=core_dir,
            html_path=html_path,
        )
        server = ThreadingHTTPServer((args.host, args.port), handler_cls)
        print(f"CEH Dashboard ativo em http://{args.host}:{args.port}/ (projeto: {default_project})")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
        return 0

    proj_dir = Path(args.project).resolve()
    git_info = parse_git_info(proj_dir)

    if args.cmd == "update":
        patch: dict[str, Any] = {}
        if args.feature:
            patch["feature_name"] = args.feature
        if args.stage:
            patch["stage"] = args.stage
        if args.risk:
            patch["risk_dial"] = args.risk
        updated = apply_feature_patch(proj_dir, patch, git_info)
        print(json.dumps(updated, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "add-task":
        updated = apply_feature_patch(
            proj_dir,
            {
                "add_task": {
                    "type": args.type,
                    "title": args.title,
                    "status": args.status,
                    "owner": args.owner,
                }
            },
            git_info,
        )
        print(json.dumps(updated, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "add-lesson":
        updated = apply_feature_patch(proj_dir, {"add_lesson": args.text}, git_info)
        print(json.dumps(updated, indent=2, ensure_ascii=False))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
