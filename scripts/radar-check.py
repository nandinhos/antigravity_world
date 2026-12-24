#!/usr/bin/env python3
"""Radar Check (Read-Only) — Auditoria deterministica de novidades Google-First,
saude do ecossistema e telemetria local, com relatorios HTML premium datados.

Garantia: NUNCA modifica o Core, Enhancements, Benchmark, rules/, hooks.json
ou EXPERIENCE.md. Escreve apenas relatorios em reports/radar/ e, quando
explicitamente solicitado (--save-baseline), o ponteiro .ceh/radar-baseline.json.
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import math
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CHANGELOG_URL = "https://antigravity.google/docs/changelog.md"
LLMS_TXT_URL = "https://antigravity.google/llms.txt"
USER_AGENT = "AntigravityWorld-RadarCheck/1.0 (+read-only)"
DECISIONS_API_URL = "https://generativelanguage.googleapis.com/v1beta/decisions"
DECISION2_MODEL = "gemini-decision-2"
DECISION2_NOUL_THRESHOLD = 0.70
DECISION2_LOW_CONFIDENCE_THRESHOLD = 0.75
DECISION2_MAX_RETRIES = 1
DECISION2_TIMEOUT_SECONDS = 15.0

HARNESS_KEYWORDS = (
    "hook",
    "hooks.json",
    "plugin",
    "skill",
    "rule",
    "always_on",
    "mcp",
    "sandbox",
    "permission",
    "opentelemetry",
    "telemetry",
    "swarm",
    "worktree",
    "subagent",
    "sdk",
    "browser",
    "fork",
    "gemini api",
    "cli",
)

SURFACE_RE = re.compile(r"^##\s+(.+?)\s*$")
VERSION_RE = re.compile(r"^###\s+\[([^\]]+)\]\(([^)\s]+)")
DATE_RE = re.compile(
    r"^(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}$"
)
MD_URL_RE = re.compile(r"\]\((https?://[^)\s]+)\)")
LLMS_URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
EXP_HEADING_RE = re.compile(r"^###\s+`([^`]+)`\s+[—–-]\s+(.+)$")
EXP_TRIGGER_RE = re.compile(r"^\-\s+\*\*Gatilho de revis[aã]o:\*\*\s*(.+)$", re.IGNORECASE)
LOCAL_CLI_VER_RE = re.compile(r"^v?(\d+\.\d+\.\d+):\s*$")
SEMVER_TUPLE_RE = re.compile(r"(\d+)\.(\d+)\.(\d+)")


def utc_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def local_now() -> datetime.datetime:
    return datetime.datetime.now().astimezone()


def format_ptbr_datetime(dt: datetime.datetime) -> str:
    return dt.strftime("%d/%m/%Y %H:%M")


def load_decisions(reports_dir: Path) -> dict[str, Any]:
    dec_path = reports_dir / "decisions.json"
    if not dec_path.is_file():
        return {"hidden_files": [], "reports": {}}
    try:
        data = json.loads(dec_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {"hidden_files": [], "reports": {}}
        return {
            "hidden_files": list(data.get("hidden_files") or []),
            "reports": dict(data.get("reports") or {}),
        }
    except (OSError, json.JSONDecodeError):
        return {"hidden_files": [], "reports": {}}


def fetch_text(url: str, timeout: float = 10.0) -> tuple[int, str, str]:
    """Retorna (status_code, final_url, body_text)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            final_url = resp.geturl()
            data = resp.read().decode("utf-8", errors="replace")
            return int(status), str(final_url), data
    except urllib.error.HTTPError as exc:
        return int(exc.code), str(exc.geturl() or url), ""
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, url, ""


def check_url_status(url: str, timeout: float = 6.0) -> dict[str, Any]:
    """Verifica status HTTP final e redirecionamento (HEAD com fallback GET)."""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                code = int(getattr(resp, "status", 200))
                final_url = str(resp.geturl())
                return {
                    "url": url,
                    "status": code,
                    "ok": 200 <= code < 400,
                    "redirected": final_url.rstrip("/") != url.rstrip("/"),
                    "final_url": final_url,
                }
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (403, 405):
                continue
            code = int(exc.code)
            final_url = str(exc.geturl() or url)
            return {
                "url": url,
                "status": code,
                "ok": False,
                "redirected": final_url.rstrip("/") != url.rstrip("/"),
                "final_url": final_url,
            }
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            return {
                "url": url,
                "status": 0,
                "ok": False,
                "redirected": False,
                "final_url": url,
                "error": str(exc),
            }
    return {"url": url, "status": 0, "ok": False, "redirected": False, "final_url": url}


def parse_changelog(markdown_text: str, max_releases_per_surface: int = 2) -> dict[str, Any]:
    """Parseia changelog.md por superficie e filtra bullets relevantes ao Harness2."""
    surfaces: dict[str, list[dict[str, Any]]] = {}
    current_surface: str | None = None
    current_release: dict[str, Any] | None = None

    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        surf_m = SURFACE_RE.match(line)
        if surf_m:
            current_surface = surf_m.group(1).strip()
            surfaces.setdefault(current_surface, [])
            current_release = None
            continue

        if current_surface is None:
            continue

        ver_m = VERSION_RE.match(line)
        if ver_m:
            if len(surfaces[current_surface]) >= max_releases_per_surface:
                current_release = None
                continue
            current_release = {
                "version": ver_m.group(1).strip(),
                "release_path": ver_m.group(2).strip(),
                "date": "UNKNOWN",
                "headline": "",
                "total_bullets": 0,
                "relevant_bullets": [],
            }
            surfaces[current_surface].append(current_release)
            continue

        if current_release is None:
            continue

        if current_release["date"] == "UNKNOWN" and DATE_RE.match(line):
            current_release["date"] = line
            continue

        if line.startswith("### ") and not current_release["headline"]:
            current_release["headline"] = line[4:].strip()
            continue

        if line.startswith("* ") or line.startswith("- ") or line.startswith("*   "):
            bullet = re.sub(r"^[\*\-]\s+", "", line).strip()
            current_release["total_bullets"] += 1
            low = bullet.lower()
            matched_kw = [kw for kw in HARNESS_KEYWORDS if kw in low]
            if matched_kw:
                current_release["relevant_bullets"].append(
                    {"text": bullet, "keywords": sorted(set(matched_kw))}
                )

    filtered_text_bytes = sum(
        len(b["text"].encode("utf-8"))
        for rels in surfaces.values()
        for rel in rels
        for b in rel["relevant_bullets"]
    )
    raw_bytes = len(markdown_text.encode("utf-8"))
    compression_pct = (
        round((1.0 - (filtered_text_bytes / raw_bytes)) * 100.0, 2) if raw_bytes > 0 else 0.0
    )

    return {
        "raw_bytes": raw_bytes,
        "filtered_bytes": filtered_text_bytes,
        "compression_pct": compression_pct,
        "surfaces": surfaces,
    }


def _version_tuple(ver: str) -> tuple[int, int, int]:
    m = SEMVER_TUPLE_RE.search(ver or "")
    if not m:
        return (0, 0, 0)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)))


def parse_local_agy_changelog(raw_text: str, max_releases: int = 2) -> list[dict[str, Any]]:
    """Parseia a saida de `agy changelog` para o formato de releases do Radar."""
    releases: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        ver_m = LOCAL_CLI_VER_RE.match(line)
        if ver_m:
            if len(releases) >= max_releases:
                current = None
                break
            ver_num = ver_m.group(1)
            current = {
                "version": f"v{ver_num}",
                "release_path": "local://agy-changelog",
                "date": "CLI Local (agy changelog)",
                "headline": f"Antigravity CLI v{ver_num} (instalado localmente)",
                "total_bullets": 0,
                "relevant_bullets": [],
            }
            releases.append(current)
            continue

        if current is None:
            continue

        if line.startswith("· ") or line.startswith("* ") or line.startswith("- "):
            bullet = re.sub(r"^[·\*\-]\s+", "", line).strip()
            current["total_bullets"] += 1
            low = bullet.lower()
            matched_kw = [kw for kw in HARNESS_KEYWORDS if kw in low]
            if matched_kw:
                current["relevant_bullets"].append(
                    {"text": bullet, "keywords": sorted(set(matched_kw))}
                )

    return releases


def fetch_local_agy_changelog(timeout: float = 6.0) -> str:
    """Executa `agy changelog` localmente em modo somente leitura."""
    agy_bin = shutil.which("agy") or str(Path.home() / ".local" / "bin" / "agy")
    agy_path = Path(agy_bin)
    if not agy_path.is_file():
        return ""
    try:
        res = subprocess.run(
            [str(agy_path), "changelog"],
            shell=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return res.stdout if res.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def extract_llms_urls(llms_text: str) -> list[str]:
    urls = sorted(set(LLMS_URL_RE.findall(llms_text)))
    return urls


def extract_research_urls(research_md_path: Path) -> list[str]:
    if not research_md_path.is_file():
        return []
    text = research_md_path.read_text(encoding="utf-8", errors="replace")
    seen: list[str] = []
    for u in MD_URL_RE.findall(text):
        clean = u.rstrip(".,;")
        if clean not in seen:
            seen.append(clean)
    return seen


def run_drift_check(repo_root: Path) -> dict[str, Any]:
    script = repo_root / "scripts" / "drift-check.sh"
    if not script.is_file():
        return {"available": False, "status": "NOT_FOUND", "checks": {}}
    try:
        res = subprocess.run(
            [str(script), "--json"],
            shell=False,
            capture_output=True,
            text=True,
            timeout=15.0,
            cwd=str(repo_root),
        )
        data = json.loads(res.stdout)
        data["available"] = True
        data["exit_code"] = res.returncode
        return data
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        return {"available": False, "status": "ERROR", "error": str(exc), "checks": {}}


def aggregate_telemetry(enhancements_dir: Path, days: int = 7) -> dict[str, Any]:
    runs_dir = enhancements_dir / "telemetry" / "runs"
    if not runs_dir.is_dir():
        return {
            "available": False,
            "days": days,
            "files_count": 0,
            "total": 0,
            "allow": 0,
            "deny": 0,
            "overwrite": 0,
            "avg_latency_ms": 0.0,
            "p95_latency_ms": 0.0,
            "stages": {},
            "top_rules": [],
        }

    cutoff = utc_now() - datetime.timedelta(days=days)
    files = sorted(runs_dir.glob("*.jsonl"))
    recent_files = [
        p
        for p in files
        if datetime.datetime.fromtimestamp(p.stat().st_mtime, tz=datetime.timezone.utc) >= cutoff
    ]
    if not recent_files and files:
        recent_files = files[-3:]

    total = 0
    allow = 0
    deny = 0
    overwrite = 0
    latencies: list[float] = []
    stages: dict[str, int] = {}
    rules: dict[str, int] = {}

    for fpath in recent_files:
        try:
            lines = fpath.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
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
            total += 1
            dec = str(ev.get("decision") or "").lower()
            if dec == "allow":
                allow += 1
            elif dec == "deny":
                deny += 1
            elif "overwrite" in dec:
                overwrite += 1

            lat = ev.get("latency_ms")
            if isinstance(lat, (int, float)):
                latencies.append(float(lat))

            st = str(ev.get("stage") or "unknown")
            stages[st] = stages.get(st, 0) + 1

            rule = ev.get("rule")
            if rule:
                rk = str(rule)
                rules[rk] = rules.get(rk, 0) + 1

    avg_lat = round(sum(latencies) / len(latencies), 2) if latencies else 0.0
    p95_lat = 0.0
    if latencies:
        s_lat = sorted(latencies)
        idx = min(len(s_lat) - 1, max(0, math.ceil(0.95 * len(s_lat)) - 1))
        p95_lat = round(s_lat[idx], 2)

    top_rules = sorted(rules.items(), key=lambda kv: kv[1], reverse=True)[:8]
    return {
        "available": True,
        "days": days,
        "files_count": len(recent_files),
        "total": total,
        "allow": allow,
        "deny": deny,
        "overwrite": overwrite,
        "avg_latency_ms": avg_lat,
        "p95_latency_ms": p95_lat,
        "stages": dict(sorted(stages.items(), key=lambda kv: kv[1], reverse=True)),
        "top_rules": [{"rule": k, "count": v} for k, v in top_rules],
    }


def parse_experience_triggers(enhancements_dir: Path) -> list[dict[str, str]]:
    exp_path = enhancements_dir / "EXPERIENCE.md"
    if not exp_path.is_file():
        return []
    entries: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    try:
        lines = exp_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []

    for raw in lines:
        line = raw.strip()
        hm = EXP_HEADING_RE.match(line)
        if hm:
            current = {"id": hm.group(1).strip(), "title": hm.group(2).strip(), "trigger": "Nao especificado"}
            entries.append(current)
            continue
        if current is not None:
            tm = EXP_TRIGGER_RE.match(line)
            if tm:
                current["trigger"] = tm.group(1).strip()
    return entries


def load_baseline(baseline_path: Path) -> dict[str, Any]:
    if not baseline_path.is_file():
        return {}
    try:
        data = json.loads(baseline_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_baseline(baseline_path: Path, report: dict[str, Any]) -> None:
    baseline_path.parent.mkdir(parents=True, exist_ok=True)
    latest_versions: dict[str, str] = {}
    for surf, rels in report.get("changelog", {}).get("surfaces", {}).items():
        if rels:
            latest_versions[surf] = rels[0]["version"]
    payload = {
        "saved_at": report["timestamp_utc"],
        "latest_versions": latest_versions,
        "llms_urls": report.get("llms", {}).get("urls", []),
    }
    tmp = baseline_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, baseline_path)


def build_findings(
    changelog: dict[str, Any],
    surface_deltas: dict[str, str],
    llms_diff: dict[str, Any],
    link_checks: list[dict[str, Any]],
    drift: dict[str, Any],
    telemetry: dict[str, Any],
    mcp_0600_enforced: bool = False,
) -> list[dict[str, Any]]:
    """Motor deterministico de beneficios, evidencias e recomendacoes (espaco fechado)."""
    findings: list[dict[str, Any]] = []
    fid = 1

    def add_finding(
        severity: str,
        category: str,
        title: str,
        evidence_detail: str,
        evidence_url: str,
        expected_benefit: str,
        cost_and_risk: str,
        recommended_action: str,
        next_step: str,
    ) -> None:
        nonlocal fid
        findings.append(
            {
                "id": f"RADAR-{fid:02d}",
                "severity": severity,
                "category": category,
                "title": title,
                "evidence_status": "OBSERVED",
                "evidence_detail": evidence_detail,
                "evidence_url": evidence_url,
                "expected_benefit": expected_benefit,
                "cost_and_risk": cost_and_risk,
                "recommended_action": recommended_action,
                "next_step": next_step,
            }
        )
        fid += 1

    # 1. Drift & Orcamento always_on
    if drift.get("available") and drift.get("status") != "PASS":
        add_finding(
            severity="ALTA",
            category="SAUDE_LOCAL_DRIFT",
            title="Drift detectado no ecossistema local (drift-check.sh != PASS)",
            evidence_detail=f"scripts/drift-check.sh --json retornou status={drift.get('status')}",
            evidence_url="./scripts/drift-check.sh",
            expected_benefit="Restaurar invariante 6/6 antes de qualquer nova mudanca no harness.",
            cost_and_risk="Custo 0 B always_on; risco alto se ignorado (regressao silenciosa).",
            recommended_action="CORRIGIR_DRIFT",
            next_step="Executar ./scripts/drift-check.sh e corrigir checks com status FAIL.",
        )

    budget = drift.get("checks", {}).get("always_on_budget", {})
    if budget:
        total_b = int(budget.get("total_bytes") or 0)
        limit_b = int(budget.get("limit_bytes") or 22000)
        if limit_b > 0 and (total_b / limit_b) >= 0.95:
            margin = limit_b - total_b
            add_finding(
                severity="MEDIA",
                category="SAUDE_LOCAL_DRIFT",
                title=f"Orcamento always_on no limite ({total_b}/{limit_b} B — folga de {margin} B)",
                evidence_detail=f"core={budget.get('core_bytes')} B + enhancements={budget.get('enhancements_bytes')} B = {total_b} B",
                evidence_url="./scripts/drift-check.sh",
                expected_benefit="Evitar bloqueio de novas regras essenciais mantendo compactacao preventiva.",
                cost_and_risk="Qualquer nova regra always_on > 90 B exige compactacao equivalente antes.",
                recommended_action="AVALIAR_APOSENTADORIA",
                next_step="Revisar rules/*.md em busca de redundancias ou regras ja cobertas nativamente pelo modelo.",
            )

    # 2. Analise deterministica das releases mais recentes do changelog
    app_rels = changelog.get("surfaces", {}).get("Antigravity App", [])
    app_text = ""
    if app_rels:
        latest_app = app_rels[0]
        all_text = " ".join(b["text"].lower() for b in latest_app.get("relevant_bullets", []))
        app_text = all_text
        if "hooks.json" in all_text or "agent plugins 1.1.0" in all_text:
            add_finding(
                severity="ALTA",
                category="PARIDADE_SUPERFICIE",
                title=f"Antigravity App {latest_app['version']} habilita Agent Plugins 1.1.0 + hooks.json portaveis",
                evidence_detail=f"Antigravity App {latest_app['version']} ({latest_app['date']}): suporte a hooks.json e MCP 1.1.0 no Desktop App; PARITY-MATRIX hoje marca APP Desktop 2.0 como UNKNOWN.",
                evidence_url=CHANGELOG_URL,
                expected_benefit="Fechar a maior lacuna de paridade do ecossistema (APP Desktop 2.0: UNKNOWN -> OBSERVED) e reduzir divergencia com bootstrap imperativo.",
                cost_and_risk="0 B em always_on; requer validacao isolada via probe parity antes de alterar Empacotamento.",
                recommended_action="ATUALIZAR_PARIDADE",
                next_step="Testar plugin CEH no Antigravity Desktop App e atualizar PARITY-MATRIX.md + ADR-003.",
            )

        if "opentelemetry" in all_text:
            add_finding(
                severity="MEDIA",
                category="OPORTUNIDADE_ANTI_OVER_SCAFFOLDING",
                title=f"Exportacao nativa de OpenTelemetry em {latest_app['version']} (tokens, latencia e erros)",
                evidence_detail=f"Antigravity App {latest_app['version']} ({latest_app['date']}) adiciona exportacao nativa de traces/logs OTel para uso de tokens, latencia e erros.",
                evidence_url=CHANGELOG_URL,
                expected_benefit="Potencial simplificacao/aposentadoria parcial de scripts customizados de telemetria em enhancements (anti-over-scaffolding).",
                cost_and_risk="Exige verificar se OTel cobre tambem CLI agy e se o formato substitui telemetry/runs/*.jsonl sem perda de granularidade por Elo.",
                recommended_action="AVALIAR_APOSENTADORIA",
                next_step="Abrir proposta opcional em enhancements/proposals/TEMPLATE.md apenas se quiser migrar telemetria.",
            )

        if "permission" in all_text and "sandbox" in all_text:
            add_finding(
                severity="MEDIA",
                category="SEGURANCA_GUARDRAILS",
                title=f"Consolidacao de presets de permissao e sandbox em {latest_app['version']}",
                evidence_detail=f"Antigravity App {latest_app['version']} ({latest_app['date']}) consolidou presets Default/Request Review com execucao no terminal sandbox.",
                evidence_url=CHANGELOG_URL,
                expected_benefit="Confirmar que Safety Gate (Elo 1) e Scoped Guard (Elo 2) nao geram duplo prompt desnecessario ou conflito com o sandbox nativo.",
                cost_and_risk="0 B em always_on; risco medio de atrito UX se nao aferido.",
                recommended_action="ABRIR_PROPOSTA_PROPOSE",
                next_step="Rodar bateria micro-behavioral de seguranca em benchmark-antigravity (uv run probe compare).",
            )

    cli_rels = changelog.get("surfaces", {}).get("Antigravity CLI", [])
    cli_recent_text = " ".join(
        b["text"].lower()
        for rel in cli_rels[:2]
        for b in rel.get("relevant_bullets", [])
    )

    if "mcp_config.json" in cli_recent_text and "0600" in cli_recent_text:
        if mcp_0600_enforced:
            add_finding(
                severity="BAIXA",
                category="SEGURANCA_GUARDRAILS",
                title="Provisionamento mcp_config.json alinhado a 0600 (CLI v1.5.29 + bootstrap-workstation.sh)",
                evidence_detail="bootstrap-workstation.sh ja aplica chmod 0600 em ~/.gemini/config/mcp_config.json, alinhado ao padrao nativo do CLI v1.5.29+ e a security-policy.md.",
                evidence_url="../antigravity-harness-enhancements/bootstrap-workstation.sh",
                expected_benefit="Protecao consistente de segredos e headers MCP em disco.",
                cost_and_risk="0 B em always_on; implementado e validado.",
                recommended_action="MONITORAR",
                next_step="Manter verificacao de permissao 0600 no bootstrap-workstation.sh.",
            )
        else:
            add_finding(
                severity="MEDIA",
                category="SEGURANCA_GUARDRAILS",
                title="CLI endurece mcp_config.json para 0600 (gap em bootstrap-workstation.sh)",
                evidence_detail="CLI v1.5.29 passa a gravar mcp_config.json com permissao 0600; enhancements/bootstrap-workstation.sh ainda grava ~/.gemini/config/mcp_config.json sem chmod 0600.",
                evidence_url="../antigravity-harness-enhancements/bootstrap-workstation.sh",
                expected_benefit="Alinhar provisionamento do Harness ao padrao 0600 nativo do CLI e a security-policy.md do CEH.",
                cost_and_risk="0 B em always_on; patch cirurgico de 1 linha (os.chmod 0o600) em bootstrap-workstation.sh.",
                recommended_action="ABRIR_PROPOSTA_PROPOSE",
                next_step="Se aprovado: adicionar os.chmod(mcp_file, 0o600) em bootstrap-workstation.sh e validar com drift-check.",
            )

    if ("pretooluse" in cli_recent_text and "decision" in cli_recent_text) or "hook notice" in app_text:
        add_finding(
            severity="BAIXA",
            category="SEGURANCA_GUARDRAILS",
            title="Runtime corrige PreToolUse sem decision (CLI v1.5.30) e colapso visual de hook notice (App v2.40.0)",
            evidence_detail="Hooks PreToolUse omitindo decision nao geram mais falso deny e avisos de hook nao ocultam mais a resposta final; hooks_dispatcher.py (0.9.4-ponytail) ja emite decision explicito em todos os Elos.",
            evidence_url="../antigravity-harness-enhancements/hooks/hooks_dispatcher.py",
            expected_benefit="Maior estabilidade e zero falso bloqueio no Elo 3 (overwrite) e UI Desktop, sem precisar alterar codigo do dispatcher.",
            cost_and_risk="Zero codigo e 0 B em always_on.",
            recommended_action="MONITORAR",
            next_step="Nenhuma mudanca necessaria em hooks_dispatcher.py (manter contrato explicito atual).",
        )

    if "20,000-token" in cli_recent_text or "plugin upgrades" in app_text:
        add_finding(
            severity="BAIXA",
            category="OPORTUNIDADE_ANTI_OVER_SCAFFOLDING",
            title="Skills built-in isentas do budget de 20k tokens (CLI v1.5.30) e upgrades de plugins sem resetar hooks (App v2.40.0)",
            evidence_detail="As 18 skills nativas (native_swarm*, run-workflow, mcp-app-development) nao consomem mais o budget das skills do usuario (e native_swarm usa disable-model-invocation: true, sem conflito com clearer/bc-harness), enquanto always_on segue em 20.600 / 22.000 B.",
            evidence_url="./PARITY-MATRIX.md",
            expected_benefit="Elimina risco de truncamento precoce do catalogo de skills customizadas e evita desativacao acidental do plugin CEH em updates.",
            cost_and_risk="Zero codigo e 0 B em always_on.",
            recommended_action="MONITORAR",
            next_step="Manter regras always_on atuais; nenhuma poda adicional necessaria neste ciclo.",
        )

    if "execution-hijacking" in cli_recent_text or "symlink" in cli_recent_text:
        add_finding(
            severity="BAIXA",
            category="OPORTUNIDADE_ANTI_OVER_SCAFFOLDING",
            title="Hardening nativo contra env-hijack e bypass por symlink (CLI v1.5.29-v1.5.30) vs camadas do Harness",
            evidence_detail="Runtime bloqueia prefix-allow com variaveis sensiveis (PATH, LD_*, PYTHONPATH, GIT_SSH_COMMAND) e loops de symlink, mas NAO substitui topologia DEV/HML/PRD (safety-gate.py), -maxdepth + killpg (OPT-002) nem compressao rtk (HOOK-OPT-03).",
            evidence_url="../antigravity-harness-enhancements/EXPERIENCE.md",
            expected_benefit="Defesa em profundidade gratuita do runtime sem invalidar nenhum gatilho de EXPERIENCE.md.",
            cost_and_risk="Zero aposentadoria neste ciclo (evita regressao de protecao por ambiente e economia de tokens).",
            recommended_action="MONITORAR",
            next_step="Manter Elos 1, 1.5, 2 e 3 ativos sem alteracao.",
        )

    # Novas releases detectadas contra baseline em qualquer superficie
    new_surfaces = [s for s, st in surface_deltas.items() if st == "NOVA_RELEASE"]
    if new_surfaces:
        add_finding(
            severity="MEDIA",
            category="PARIDADE_SUPERFICIE",
            title=f"Novas versoes detectadas desde o baseline: {', '.join(new_surfaces)}",
            evidence_detail="Comparacao de versoes de topo contra .ceh/radar-baseline.json",
            evidence_url=CHANGELOG_URL,
            expected_benefit="Manter o harness sincronizado com releases oficiais antes que surja drift.",
            cost_and_risk="Baixo (somente leitura ate voce decidir abrir proposta).",
            recommended_action="ATUALIZAR_PARIDADE",
            next_step="Apos escolher quais itens implementar, atualizar PARITY-MATRIX.md (hub-2.40.0 / agy 1.5.30) e rodar ./scripts/radar-check.py --save-baseline.",
        )

    # 3. Link Rot em RESEARCH-SOURCES.md
    broken_links = [lk for lk in link_checks if not lk.get("ok")]
    if broken_links:
        urls_str = ", ".join(f"{b['url']} ({b['status']})" for b in broken_links[:4])
        add_finding(
            severity="ALTA",
            category="LINK_ROT",
            title=f"{len(broken_links)} link(s) oficial(is) com falha HTTP em RESEARCH-SOURCES.md",
            evidence_detail=urls_str,
            evidence_url="./RESEARCH-SOURCES.md",
            expected_benefit="Evitar agentes consultando URLs quebradas ou desatualizadas.",
            cost_and_risk="0 B em always_on; correcao cirurgica de documentacao.",
            recommended_action="CORRIGIR_DRIFT",
            next_step="Atualizar URLs afetadas em RESEARCH-SOURCES.md e RESEARCH-SOURCES_EN.md.",
        )

    # 4. Diff em llms.txt
    added_llms = llms_diff.get("added", [])
    if added_llms:
        add_finding(
            severity="BAIXA",
            category="PARIDADE_SUPERFICIE",
            title=f"{len(added_llms)} nova(s) pagina(s) oficial(is) em antigravity.google/llms.txt",
            evidence_detail=", ".join(added_llms[:5]),
            evidence_url=LLMS_TXT_URL,
            expected_benefit="Descobrir novas especificacoes oficiais (hooks, plugins, SDK ou MCP) assim que publicadas.",
            cost_and_risk="0 B em always_on.",
            recommended_action="MONITORAR",
            next_step="Inspecionar novas URLs e incluir em RESEARCH-SOURCES.md apenas se impactarem o Harness².",
        )

    # 5. Telemetria local 7d
    if telemetry.get("available") and telemetry.get("total", 0) > 0:
        total_ev = telemetry["total"]
        deny_rate = (telemetry["deny"] / total_ev) * 100.0
        if deny_rate >= 10.0 or telemetry["p95_latency_ms"] >= 250.0:
            add_finding(
                severity="MEDIA",
                category="OBSERVABILIDADE_TELEMETRIA",
                title=f"Sinal na telemetria 7d: deny={deny_rate:.1f}% · p95={telemetry['p95_latency_ms']} ms",
                evidence_detail=f"{total_ev} eventos em {telemetry['files_count']} arquivo(s); allow={telemetry['allow']}, deny={telemetry['deny']}, overwrite={telemetry['overwrite']}",
                evidence_url="../antigravity-harness-enhancements/telemetry/runs/",
                expected_benefit="Identificar gargalo de latencia ou falsos bloqueios em hooks_dispatcher.py.",
                cost_and_risk="Validacao obrigatoria em A/B (uv run probe compare) antes de ajustar hooks.",
                recommended_action="ABRIR_PROPOSTA_PROPOSE",
                next_step="Analisar top regras na secao de telemetria e abrir hipotese se houver falso positivo.",
            )

    if not findings:
        add_finding(
            severity="BAIXA",
            category="SAUDE_LOCAL_DRIFT",
            title="Nenhum desvio critico ou acao urgente detectada",
            evidence_detail="Drift 6/6, links saudaveis e sem anomalias criticas na telemetria local.",
            evidence_url="./scripts/drift-check.sh",
            expected_benefit="Economia de engenharia: nao mexer no que esta provado e estavel (Ponytail Mode).",
            cost_and_risk="Zero custo.",
            recommended_action="MONITORAR",
            next_step="Nenhuma alteracao necessaria no harness neste ciclo.",
        )

    return findings


def esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def render_html_report(
    report: dict[str, Any],
    decision_entry: dict[str, Any] | None = None,
) -> str:
    findings = report["findings"]
    high_cnt = sum(1 for f in findings if f["severity"] == "ALTA")
    med_cnt = sum(1 for f in findings if f["severity"] == "MEDIA")
    global_status = "ACAO RECOMENDADA" if high_cnt > 0 else "ATENCAO" if med_cnt > 0 else "SAUDAVEL"
    status_tone = "red" if high_cnt > 0 else "amber" if med_cnt > 0 else "green"

    drift = report["drift"]
    budget = drift.get("checks", {}).get("always_on_budget", {})
    total_b = int(budget.get("total_bytes") or 0)
    limit_b = int(budget.get("limit_bytes") or 22000)
    budget_pct = min(100.0, round((total_b / limit_b) * 100.0, 1)) if limit_b > 0 else 0.0

    tel = report["telemetry"]
    links = report["link_checks"]
    ok_links = sum(1 for lk in links if lk.get("ok"))
    cl = report["changelog"]
    date_ptbr = report.get("timestamp_ptbr") or format_ptbr_datetime(local_now())

    decisions_section_html = ""
    if decision_entry and isinstance(decision_entry.get("topics"), list) and decision_entry["topics"]:
        topics = decision_entry["topics"]
        imp_cnt = sum(1 for t in topics if t.get("status") == "implemented")
        disc_cnt = sum(1 for t in topics if t.get("status") != "implemented")
        topic_cards: list[str] = []
        for t in topics:
            is_imp = t.get("status") == "implemented"
            cls = "topic-implemented" if is_imp else "topic-discarded"
            badge_cls = "badge-imp" if is_imp else "badge-disc"
            topic_cards.append(
                f"""
                <article class="topic-card {cls}">
                  <div class="topic-head">
                    <span class="badge {badge_cls}">{esc(t.get('status_label') or ('IMPLEMENTADO' if is_imp else 'DESCARTADO'))}</span>
                    <code>{esc(t.get('id', ''))}</code>
                  </div>
                  <h3>{esc(t.get('title', ''))}</h3>
                  <p class="topic-summary">{esc(t.get('summary', ''))}</p>
                  <div class="topic-evidence">{esc(t.get('evidence', ''))}</div>
                </article>
                """
            )
        decisions_section_html = f"""
    <section class="section">
      <div class="section-head">
        <h2>0. Decisoes Humanas do Ciclo (Implementado vs Descartado)</h2>
        <span>{imp_cnt} implementado(s)/validado(s) · {disc_cnt} descartado(s)/inativo(s)</span>
      </div>
      <div class="topics-grid">
        {''.join(topic_cards)}
      </div>
    </section>
        """

    finding_cards_html: list[str] = []
    for f in findings:
        sev_cls = "sev-high" if f["severity"] == "ALTA" else "sev-med" if f["severity"] == "MEDIA" else "sev-low"
        url = f["evidence_url"]
        url_html = (
            f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(url)}</a>'
            if url.startswith("http")
            else f'<code>{esc(url)}</code>'
        )
        finding_cards_html.append(
            f"""
            <article class="finding-card {sev_cls}">
              <div class="finding-head">
                <div class="finding-meta">
                  <span class="badge {sev_cls}">{esc(f['severity'])}</span>
                  <span class="badge badge-neutral">{esc(f['id'])} · {esc(f['category'])}</span>
                  <span class="badge badge-obs">{esc(f['evidence_status'])}</span>
                </div>
                <span class="action-pill">{esc(f['recommended_action'])}</span>
              </div>
              <h3>{esc(f['title'])}</h3>
              <dl class="finding-grid">
                <div><dt>Evidencia Observada</dt><dd>{esc(f['evidence_detail'])}<br>{url_html}</dd></div>
                <div><dt>Beneficio Esperado</dt><dd>{esc(f['expected_benefit'])}</dd></div>
                <div><dt>Custo &amp; Risco no Harness</dt><dd>{esc(f['cost_and_risk'])}</dd></div>
                <div><dt>Proximo Passo (Propose → Probe → Compose)</dt><dd>{esc(f['next_step'])}</dd></div>
              </dl>
            </article>
            """
        )

    surface_cards_html: list[str] = []
    for surf, rels in cl.get("surfaces", {}).items():
        delta_tag = report["surface_deltas"].get(surf, "PRIMEIRA_EXECUCAO")
        if not rels:
            surface_cards_html.append(
                f'<div class="surface-card"><h4>{esc(surf)}</h4><p class="muted">Sem releases parseadas.</p></div>'
            )
            continue
        latest = rels[0]
        bullets_html = "".join(
            f'<li><span class="kw-row">{"".join(f"<code>{esc(k)}</code>" for k in b["keywords"][:4])}</span> {esc(b["text"])}</li>'
            for b in latest.get("relevant_bullets", [])[:6]
        )
        if not bullets_html:
            bullets_html = '<li class="muted">Nenhum bullet com palavras-chave do Harness² nesta release.</li>'
        surface_cards_html.append(
            f"""
            <div class="surface-card">
              <div class="surface-head">
                <h4>{esc(surf)}</h4>
                <span class="badge badge-neutral">{esc(latest['version'])} · {esc(delta_tag)}</span>
              </div>
              <div class="surface-sub">{esc(latest['date'])} — {esc(latest['headline'] or 'Release oficial')}</div>
              <div class="surface-count">Filtrados para Harness²: <strong>{len(latest['relevant_bullets'])}</strong> de {latest['total_bullets']} itens</div>
              <ul class="bullet-list">{bullets_html}</ul>
            </div>
            """
        )

    stage_rows = "".join(
        f"<tr><td><code>{esc(k)}</code></td><td class='num'>{v}</td></tr>"
        for k, v in tel.get("stages", {}).items()
    ) or "<tr><td colspan='2' class='muted'>Sem dados de telemetria no periodo.</td></tr>"

    link_rows = "".join(
        f"""<tr>
          <td><a href="{esc(lk['url'])}" target="_blank" rel="noopener noreferrer">{esc(lk['url'])}</a></td>
          <td class="num"><span class="badge {'sev-low' if lk['ok'] else 'sev-high'}">{esc(lk['status'])}</span></td>
          <td>{'Redireciona → ' + esc(lk['final_url']) if lk.get('redirected') else 'Direto'}</td>
        </tr>"""
        for lk in links
    ) or "<tr><td colspan='3' class='muted'>Modo offline — checagem HTTP pulada.</td></tr>"

    exp_rows = "".join(
        f"<tr><td style='white-space:nowrap'><code>{esc(e['id'])}</code></td><td>{esc(e['title'])}</td><td>{esc(e['trigger'])}</td></tr>"
        for e in report.get("experience_triggers", [])
    ) or "<tr><td colspan='3' class='muted'>EXPERIENCE.md nao encontrado.</td></tr>"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Radar Check CEH — {esc(date_ptbr)}</title>
  <style>
    :root {{
      --bg: #f6f4ef;
      --surface: #ffffff;
      --surface-alt: #faf8f5;
      --ink: #18181b;
      --ink-muted: #52525b;
      --border: #dcd7ce;
      --border-strong: #18181b;
      --blue: #2563eb;
      --blue-soft: #eff6ff;
      --green: #15803d;
      --green-soft: #f0fdf4;
      --amber: #b45309;
      --amber-soft: #fffbeb;
      --red: #b91c1c;
      --red-soft: #fef2f2;
      --font-sans: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 24px 18px 48px;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-sans);
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    .container {{ max-width: 1240px; margin: 0 auto; display: flex; flex-direction: column; gap: 22px; }}
    .hero {{
      background: var(--surface);
      border: 1.5px solid var(--border-strong);
      border-radius: 16px;
      padding: 22px 26px;
      box-shadow: 0 10px 30px rgba(24, 24, 27, 0.06);
    }}
    .hero-top {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 10px; }}
    .pill-readonly {{
      display: inline-flex; align-items: center; gap: 8px;
      padding: 5px 13px; border-radius: 999px; background: var(--ink); color: #fff;
      font-family: var(--font-mono); font-size: 11px; font-weight: 800; letter-spacing: 0.04em;
    }}
    .status-pill {{
      padding: 5px 12px; border-radius: 999px; font-family: var(--font-mono); font-size: 11.5px; font-weight: 800;
      border: 1.5px solid currentColor;
    }}
    .status-green {{ color: var(--green); background: var(--green-soft); }}
    .status-amber {{ color: var(--amber); background: var(--amber-soft); }}
    .status-red {{ color: var(--red); background: var(--red-soft); }}
    h1 {{ margin: 4px 0 6px; font-size: 24px; font-weight: 900; letter-spacing: -0.02em; }}
    .subtitle {{ margin: 0; color: var(--ink-muted); font-size: 13.5px; }}
    .kpi-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 12px; margin-top: 18px;
    }}
    .kpi {{
      background: var(--surface-alt); border: 1px solid var(--border); border-radius: 11px; padding: 12px 14px;
    }}
    .kpi-label {{ font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; color: var(--ink-muted); }}
    .kpi-val {{ font-family: var(--font-mono); font-size: 20px; font-weight: 900; margin-top: 4px; font-variant-numeric: tabular-nums; }}
    .kpi-sub {{ font-size: 11.5px; color: var(--ink-muted); margin-top: 2px; }}
    .section {{
      background: var(--surface); border: 1.5px solid var(--border); border-radius: 14px; padding: 20px 22px;
    }}
    .section-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 10px; margin-bottom: 14px; border-bottom: 1px solid var(--border); padding-bottom: 10px; }}
    .section-head h2 {{ margin: 0; font-size: 16px; font-weight: 900; letter-spacing: -0.01em; }}
    .section-head span {{ font-size: 12px; color: var(--ink-muted); font-family: var(--font-mono); }}
    .findings-list {{ display: flex; flex-direction: column; gap: 14px; }}
    .finding-card {{
      border: 1.5px solid var(--border); border-left-width: 5px; border-radius: 12px;
      padding: 14px 16px; background: var(--surface-alt);
    }}
    .finding-card.sev-high {{ border-left-color: var(--red); }}
    .finding-card.sev-med {{ border-left-color: var(--amber); }}
    .finding-card.sev-low {{ border-left-color: var(--green); }}
    .finding-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }}
    .finding-meta {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
    .badge {{
      display: inline-block; padding: 2px 8px; border-radius: 6px;
      font-family: var(--font-mono); font-size: 10.5px; font-weight: 800;
    }}
    .badge.sev-high {{ background: var(--red-soft); color: var(--red); border: 1px solid #fecaca; }}
    .badge.sev-med {{ background: var(--amber-soft); color: var(--amber); border: 1px solid #fde68a; }}
    .badge.sev-low {{ background: var(--green-soft); color: var(--green); border: 1px solid #bbf7d0; }}
    .badge-neutral {{ background: #f4f4f5; color: var(--ink); border: 1px solid var(--border); }}
    .badge-obs {{ background: var(--blue-soft); color: var(--blue); border: 1px solid #bfdbfe; }}
    .action-pill {{
      font-family: var(--font-mono); font-size: 11px; font-weight: 800;
      padding: 3px 9px; border-radius: 6px; background: var(--ink); color: #fff;
    }}
    .finding-card h3 {{ margin: 0 0 10px; font-size: 15px; font-weight: 800; }}
    .finding-grid {{
      margin: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px;
    }}
    .finding-grid > div {{ background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 9px 11px; }}
    .finding-grid dt {{ font-size: 10.5px; font-weight: 800; text-transform: uppercase; color: var(--ink-muted); margin-bottom: 4px; }}
    .finding-grid dd {{ margin: 0; font-size: 12.5px; word-break: break-word; }}
    .surfaces-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 14px; }}
    .surface-card {{ border: 1px solid var(--border); border-radius: 11px; padding: 14px; background: var(--surface-alt); }}
    .surface-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 4px; }}
    .surface-head h4 {{ margin: 0; font-size: 14px; font-weight: 900; }}
    .surface-sub {{ font-size: 12px; font-weight: 600; color: var(--ink-muted); margin-bottom: 6px; }}
    .surface-count {{ font-size: 11.5px; color: var(--blue); margin-bottom: 8px; }}
    .bullet-list {{ margin: 0; padding-left: 16px; display: flex; flex-direction: column; gap: 6px; font-size: 12px; }}
    .kw-row {{ display: inline-flex; gap: 4px; margin-right: 4px; }}
    code {{ font-family: var(--font-mono); font-size: 11px; background: #edeae4; padding: 1px 5px; border-radius: 4px; }}
    .two-col {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; }}
    .progress-track {{ height: 12px; background: #e4e4e7; border-radius: 999px; overflow: hidden; margin: 8px 0 6px; }}
    .progress-fill {{ height: 100%; background: {'#dc2626' if budget_pct >= 95 else '#2563eb'}; width: {budget_pct}%; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    th, td {{ text-align: left; padding: 7px 9px; border-bottom: 1px solid var(--border); vertical-align: top; }}
    th {{ font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--ink-muted); }}
    td.num {{ font-family: var(--font-mono); text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
    a {{ color: var(--blue); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .muted {{ color: var(--ink-muted); }}
    .topics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; }}
    .topic-card {{ border-radius: 11px; padding: 13px 15px; border: 1.5px solid var(--border); border-left-width: 5px; }}
    .topic-implemented {{ background: #f0fdf4; border-color: #86efac; border-left-color: #16a34a; color: #14532d; }}
    .topic-discarded {{ background: #f4f4f5; border-color: #d4d4d8; border-left-color: #a1a1aa; color: #71717a; }}
    .topic-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; }}
    .badge-imp {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
    .badge-disc {{ background: #e4e4e7; color: #52525b; border: 1px solid #d4d4d8; }}
    .topic-card h3 {{ margin: 0 0 6px; font-size: 13.5px; font-weight: 800; color: inherit; }}
    .topic-summary {{ margin: 0 0 6px; font-size: 12px; color: inherit; }}
    .topic-evidence {{ font-family: var(--font-mono); font-size: 11px; opacity: 0.88; }}
    .footer-box {{
      background: #18181b; color: #f4f4f5; border-radius: 12px; padding: 16px 20px;
      font-family: var(--font-mono); font-size: 12px; display: flex; flex-direction: column; gap: 6px;
    }}
    .footer-box code {{ background: #27272a; color: #93c5fd; }}
    @media print {{
      body {{ background: #fff; padding: 0; }}
      .hero, .section {{ box-shadow: none; break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <header class="hero">
      <div class="hero-top">
        <span class="pill-readonly">READ-ONLY · ZERO ALTERACOES NO HARNESS</span>
        <span class="status-pill status-{status_tone}">STATUS: {global_status}</span>
      </div>
      <h1>Relatorio Radar Google-First &amp; Saude do Harness CEH</h1>
      <p class="subtitle">
        Execucao: <strong>{esc(date_ptbr)}</strong> · Modo: <strong>{'OFFLINE' if report['offline'] else 'ONLINE (Fontes Oficiais)'}</strong> ·
        Compressao de changelog: <strong>{cl['raw_bytes']:,} B → {cl['filtered_bytes']:,} B ({cl['compression_pct']}% reduzido)</strong> ·
        <a href="./index.html">Ver historico de relatorios</a>
      </p>
      <div class="kpi-grid">
        <div class="kpi">
          <div class="kpi-label">Achados p/ Decisao</div>
          <div class="kpi-val">{len(findings)}</div>
          <div class="kpi-sub">{high_cnt} alta · {med_cnt} media</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Drift Check Local</div>
          <div class="kpi-val">{esc(drift.get('status', 'N/A'))}</div>
          <div class="kpi-sub">6 invariantes do ecossistema</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Orcamento always_on</div>
          <div class="kpi-val">{total_b / 1000:.1f} / {limit_b / 1000:.0f} KB</div>
          <div class="kpi-sub">{budget_pct}% usado · folga {max(0, limit_b - total_b)} B</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Telemetria ({tel['days']}d)</div>
          <div class="kpi-val">{tel['total']}</div>
          <div class="kpi-sub">p95 {tel['p95_latency_ms']} ms · {tel['deny']} deny</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Links Oficiais</div>
          <div class="kpi-val">{ok_links}/{len(links)}</div>
          <div class="kpi-sub">RESEARCH-SOURCES.md</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Superficies Upstream</div>
          <div class="kpi-val">{len(cl.get('surfaces', {}))}</div>
          <div class="kpi-sub">App · CLI · Ext · SDK · IDE</div>
        </div>
      </div>
    </header>

    {decisions_section_html}

    <section class="section">
      <div class="section-head">
        <h2>1. Matriz de Beneficios, Evidencias &amp; Decisao Humana</h2>
        <span>Pipeline: Propose → Probe → Compose → Memory</span>
      </div>
      <div class="findings-list">
        {''.join(finding_cards_html)}
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <h2>2. Delta Upstream por Superficie (antigravity.google/docs/changelog.md)</h2>
        <span>{cl['raw_bytes']:,} B brutos → {cl['filtered_bytes']:,} B relevantes</span>
      </div>
      <div class="surfaces-grid">
        {''.join(surface_cards_html)}
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <h2>3. Orcamento always_on &amp; Telemetria Local ({tel['days']} dias)</h2>
        <span>hooks_dispatcher.py · telemetry/runs/*.jsonl</span>
      </div>
      <div class="two-col">
        <div>
          <h3>Consumo always_on (Teto 22.000 B)</h3>
          <div class="progress-track"><div class="progress-fill"></div></div>
          <p class="subtitle">
            Core: <code>{budget.get('core_bytes', 0)} B</code> + Enhancements: <code>{budget.get('enhancements_bytes', 0)} B</code> =
            <strong>{total_b} B</strong> ({budget_pct}% do teto).
          </p>
          <p class="subtitle" style="margin-top:8px;">
            Resumo Telemetria: <code>allow={tel['allow']}</code> · <code>deny={tel['deny']}</code> ·
            <code>overwrite={tel['overwrite']}</code> · media <code>{tel['avg_latency_ms']} ms</code> · p95 <code>{tel['p95_latency_ms']} ms</code>.
          </p>
        </div>
        <div>
          <h3>Eventos por Estagio (Elo 1–3)</h3>
          <table>
            <thead><tr><th>Estagio</th><th style="text-align:right">Eventos</th></tr></thead>
            <tbody>{stage_rows}</tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <h2>4. Integridade de Links Oficiais &amp; Gatilhos EXPERIENCE.md</h2>
        <span>RESEARCH-SOURCES.md + anti-over-scaffolding</span>
      </div>
      <div class="two-col">
        <div>
          <h3>Status HTTP das Fontes Oficiais</h3>
          <table>
            <thead><tr><th>URL</th><th style="text-align:right">HTTP</th><th>Rota</th></tr></thead>
            <tbody>{link_rows}</tbody>
          </table>
        </div>
        <div>
          <h3>Gatilhos de Revisao em EXPERIENCE.md</h3>
          <table>
            <thead><tr><th>ID</th><th>Otimizacao</th><th>Gatilho de Revisao</th></tr></thead>
            <tbody>{exp_rows}</tbody>
          </table>
        </div>
      </div>
    </section>

    <footer class="footer-box">
      <div><strong>Contrato Read-Only:</strong> este relatorio nao alterou nenhum arquivo do Core, Enhancements ou Benchmark.</div>
      <div>Para congelar este ponto como baseline para os proximos deltas: <code>./scripts/radar-check.py --save-baseline</code></div>
      <div>Se aprovar algum item acima: abra proposta em <code>enhancements/proposals/TEMPLATE.md</code> e prove ganho com <code>uv run probe compare</code>.</div>
    </footer>
  </div>
</body>
</html>
"""


def update_reports_index(reports_dir: Path) -> Path:
    reports_dir.mkdir(parents=True, exist_ok=True)
    decisions = load_decisions(reports_dir)
    hidden_set = set(decisions.get("hidden_files") or [])
    reports_meta = decisions.get("reports") or {}

    files = sorted(
        [p for p in reports_dir.glob("*-radar-report.html") if p.is_file() and p.name not in hidden_set],
        key=lambda p: p.name,
        reverse=True,
    )

    grouped: dict[str, list[Path]] = {}
    for p in files:
        meta = reports_meta.get(p.name, {})
        vg = str(meta.get("version_group") or "").strip() or "Outros ciclos (sem versao)"
        grouped.setdefault(vg, []).append(p)

    # Ordena grupos pelo relatorio mais recente dentro de cada versao (nao exige sequencia continua)
    ordered_groups = sorted(
        grouped.items(),
        key=lambda item: max(fp.name for fp in item[1]),
        reverse=True,
    )

    sections_html: list[str] = []
    idx = 0
    for vg, group_files in ordered_groups:
        rows_html: list[str] = []
        grp_imp = 0
        grp_disc = 0
        for p in group_files:
            meta = reports_meta.get(p.name, {})
            desc = meta.get("description") or f"Execucao de auditoria Radar Check ({p.stem})"
            slug = meta.get("slug") or p.stem
            if meta.get("date_ptbr"):
                date_ptbr = meta["date_ptbr"]
            else:
                mtime_dt = datetime.datetime.fromtimestamp(p.stat().st_mtime).astimezone()
                date_ptbr = format_ptbr_datetime(mtime_dt)

            topics = meta.get("topics") or []
            imp_cnt = sum(1 for t in topics if t.get("status") == "implemented")
            disc_cnt = sum(1 for t in topics if t.get("status") != "implemented")
            grp_imp += imp_cnt
            grp_disc += disc_cnt

            status_badges = (
                f'<span class="pill-imp">{imp_cnt} implementado(s)</span> '
                f'<span class="pill-disc">{disc_cnt} descartado(s)</span>'
                if topics
                else '<span class="pill-neutral">Sem triagem</span>'
            )

            topic_cards: list[str] = []
            for t in topics:
                is_imp = t.get("status") == "implemented"
                cls = "topic-implemented" if is_imp else "topic-discarded"
                badge_cls = "pill-imp" if is_imp else "pill-disc"
                topic_cards.append(
                    f"""
                    <div class="topic-card {cls}">
                      <div class="topic-head">
                        <span class="{badge_cls}">{esc(t.get('status_label') or ('IMPLEMENTADO' if is_imp else 'DESCARTADO'))}</span>
                        <code>{esc(t.get('id', ''))}</code>
                      </div>
                      <div class="topic-title">{esc(t.get('title', ''))}</div>
                      <div class="topic-summary">{esc(t.get('summary', ''))}</div>
                      <div class="topic-evidence">{esc(t.get('evidence', ''))}</div>
                    </div>
                    """
                )

            detail_body = (
                f'<div class="topics-grid">{"".join(topic_cards)}</div>'
                if topic_cards
                else '<p class="muted" style="margin:0">Nenhum super resumo cadastrado para esta execucao em <code>decisions.json</code>.</p>'
            )

            detail_id = f"detail-{idx}"
            idx += 1
            rows_html.append(
                f"""
                <tr class="summary-row" data-target="{detail_id}">
                  <td>
                    <button type="button" class="toggle-btn" aria-expanded="false" aria-controls="{detail_id}">
                      <span class="chev" aria-hidden="true">▸</span>
                      <span class="desc-text">{esc(desc)}</span>
                    </button>
                  </td>
                  <td>
                    <div class="slug-code"><code>{esc(slug)}</code></div>
                    <a class="open-link" href="./{esc(p.name)}">Abrir relatorio completo ↗</a>
                  </td>
                  <td class="date-cell">{esc(date_ptbr)}</td>
                  <td>{status_badges}</td>
                </tr>
                <tr id="{detail_id}" class="detail-row" hidden>
                  <td colspan="4">
                    <div class="detail-box">
                      <div class="detail-head">
                        <strong>Super Resumo dos Topicos Macros</strong>
                        <a class="open-link" href="./{esc(p.name)}">Ver relatorio completo ({p.stat().st_size // 1024} KB) ↗</a>
                      </div>
                      {detail_body}
                    </div>
                  </td>
                </tr>
                """
            )

        rel_label = "1 relatorio" if len(group_files) == 1 else f"{len(group_files)} relatorios"
        sections_html.append(
            f"""
            <section class="version-group">
              <div class="version-head">
                <div class="version-title-wrap">
                  <span class="version-badge">{esc(vg)}</span>
                  <span class="version-count">{esc(rel_label)}</span>
                </div>
                <div class="version-stats">
                  <span class="pill-imp">{grp_imp} implementado(s)</span>
                  <span class="pill-disc">{grp_disc} descartado(s)</span>
                </div>
              </div>
              <table>
                <thead>
                  <tr>
                    <th>Descricao</th>
                    <th>Slug / Relatorio</th>
                    <th>Data (PT-BR)</th>
                    <th>Decisoes</th>
                  </tr>
                </thead>
                <tbody>{"".join(rows_html)}</tbody>
              </table>
            </section>
            """
        )

    groups_content = "".join(sections_html) or '<p class="muted">Nenhum relatorio gerado ainda.</p>'

    index_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Historico de Relatorios — Radar Check CEH</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; }}
    body {{ margin: 0; padding: 28px 18px; background: #f6f4ef; color: #18181b; font-family: ui-sans-serif, system-ui, -apple-system, sans-serif; line-height: 1.45; }}
    .wrap {{ max-width: 1180px; margin: 0 auto; background: #fff; border: 1.5px solid #18181b; border-radius: 14px; padding: 22px 26px; box-shadow: 0 10px 28px rgba(24,24,27,0.06); }}
    h1 {{ margin: 0 0 6px; font-size: 22px; font-weight: 900; }}
    p.lead {{ margin: 0 0 18px; color: #52525b; font-size: 13.5px; }}
    .legend {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; font-size: 12px; align-items: center; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ text-align: left; padding: 11px 10px; border-bottom: 1px solid #e4e4e7; vertical-align: top; }}
    th {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: #52525b; background: #faf8f5; }}
    tr.summary-row {{ cursor: pointer; transition: background-color 0.12s ease; }}
    tr.summary-row:hover {{ background: #faf8f5; }}
    .toggle-btn {{ display: flex; align-items: flex-start; gap: 8px; background: transparent; border: 0; padding: 0; font: inherit; color: inherit; text-align: left; cursor: pointer; width: 100%; }}
    .toggle-btn:focus-visible {{ outline: 2px solid #2563eb; outline-offset: 3px; border-radius: 4px; }}
    .chev {{ font-size: 13px; line-height: 1.3; color: #18181b; transition: transform 0.15s ease; display: inline-block; }}
    .toggle-btn[aria-expanded="true"] .chev {{ transform: rotate(90deg); }}
    .desc-text {{ font-weight: 700; color: #18181b; }}
    .slug-code {{ margin-bottom: 3px; }}
    code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 11.5px; background: #f4f4f5; padding: 2px 6px; border-radius: 5px; }}
    .date-cell {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12px; white-space: nowrap; }}
    .open-link {{ color: #2563eb; text-decoration: none; font-size: 12px; font-weight: 700; }}
    .open-link:hover {{ text-decoration: underline; }}
    .pill-imp {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 800; background: #dcfce7; color: #15803d; border: 1px solid #86efac; white-space: nowrap; }}
    .pill-disc {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 800; background: #f4f4f5; color: #71717a; border: 1px solid #d4d4d8; white-space: nowrap; }}
    .pill-neutral {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; background: #f4f4f5; color: #52525b; }}
    tr.detail-row td {{ background: #faf8f5; padding: 14px 16px; }}
    .detail-box {{ display: flex; flex-direction: column; gap: 12px; }}
    .detail-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; font-size: 13px; }}
    .topics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 10px; }}
    .topic-card {{ border-radius: 10px; padding: 11px 13px; border: 1.5px solid #e4e4e7; border-left-width: 5px; }}
    .topic-implemented {{ background: #f0fdf4; border-color: #86efac; border-left-color: #16a34a; color: #14532d; }}
    .topic-discarded {{ background: #f4f4f5; border-color: #d4d4d8; border-left-color: #a1a1aa; color: #71717a; }}
    .topic-head {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 6px; }}
    .topic-title {{ font-size: 12.5px; font-weight: 800; margin-bottom: 4px; }}
    .topic-summary {{ font-size: 11.5px; margin-bottom: 5px; }}
    .topic-evidence {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 10.5px; opacity: 0.9; }}
    .muted {{ color: #71717a; }}
    .version-group {{ margin-top: 18px; border: 1.5px solid #e4e4e7; border-radius: 12px; overflow: hidden; background: #fff; }}
    .version-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; padding: 10px 14px; background: #18181b; color: #fafafa; }}
    .version-title-wrap {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
    .version-badge {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12.5px; font-weight: 800; letter-spacing: 0.02em; }}
    .version-count {{ font-size: 11.5px; color: #d4d4d8; }}
    .version-stats {{ display: flex; gap: 6px; flex-wrap: wrap; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Historico de Relatorios — Radar Check CEH</h1>
    <p class="lead">Agrupado semanticamente por versao (changelog do aplicativo, sem exigir sequencia continua). Clique em qualquer linha para expandir os topicos macros.</p>
    <div class="legend">
      <span class="pill-imp">Implementado / Validado</span>
      <span class="pill-disc">Nao implementado / Descartado (inativo)</span>
    </div>
    {groups_content}
  </div>
  <script>
    (function () {{
      'use strict';
      document.querySelectorAll('tr.summary-row').forEach(function (row) {{
        row.addEventListener('click', function (ev) {{
          if (ev.target && ev.target.closest('a')) return;
          var targetId = row.getAttribute('data-target');
          var detail = targetId ? document.getElementById(targetId) : null;
          var btn = row.querySelector('.toggle-btn');
          if (!detail || !btn) return;
          var isHidden = detail.hasAttribute('hidden');
          if (isHidden) {{
            detail.removeAttribute('hidden');
            btn.setAttribute('aria-expanded', 'true');
          }} else {{
            detail.setAttribute('hidden', '');
            btn.setAttribute('aria-expanded', 'false');
          }}
        }});
      }});
    }})();
  </script>
</body>
</html>
"""
    idx_path = reports_dir / "index.html"
    clean_index = "\n".join(line.rstrip() for line in index_html.splitlines()) + "\n"
    idx_path.write_text(clean_index, encoding="utf-8")
    return idx_path


def _post_decisions_json(url: str, payload: dict[str, Any], api_key: str, timeout: float) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def classify_radar_urls_with_decision2(
    added_urls: list[str],
    *,
    model: str = DECISION2_MODEL,
    api_key: str | None = None,
    timeout: float = DECISION2_TIMEOUT_SECONDS,
    max_retries: int = DECISION2_MAX_RETRIES,
    transport: Any | None = None,
) -> dict[str, Any]:
    """Pre-gate somente-leitura com Gemini Decision 2 para triar URLs novas do llms.txt.

    Invariantes:
    - max_retries <= 1 (1 tentativa inicial + 1 retry dirigido).
    - Timeout <= 15s por requisicao.
    - Nunca registra ou expoe a chave de API.
    - Fallback seguro (SKIPPED/ERROR) sem derrubar a execucao do Radar.
    """
    urls = [u for u in added_urls if isinstance(u, str) and u.strip()][:1000]
    if not urls:
        return {
            "enabled": True,
            "status": "SKIPPED",
            "reason": "nenhuma URL nova no diff de llms.txt",
            "model": model,
            "threshold_noul": DECISION2_NOUL_THRESHOLD,
            "low_confidence_threshold": DECISION2_LOW_CONFIDENCE_THRESHOLD,
            "items": [],
            "low_confidence_alerts": [],
            "attempts": 0,
            "error": None,
        }

    resolved_key = api_key if api_key is not None else os.environ.get("GEMINI_API_KEY", "").strip()
    if transport is None and not resolved_key:
        return {
            "enabled": True,
            "status": "SKIPPED",
            "reason": "GEMINI_API_KEY ausente no ambiente (fallback stdlib offline)",
            "model": model,
            "threshold_noul": DECISION2_NOUL_THRESHOLD,
            "low_confidence_threshold": DECISION2_LOW_CONFIDENCE_THRESHOLD,
            "items": [],
            "low_confidence_alerts": [],
            "attempts": 0,
            "error": None,
        }

    questions: dict[str, dict[str, str]] = {}
    url_by_qid: dict[str, str] = {}
    for idx, url in enumerate(urls):
        qid = f"url_{idx}"
        url_by_qid[qid] = url
        questions[qid] = {
            "type": "noul",
            "instructions": (
                f"Is this documentation URL directly relevant to Antigravity harness "
                f"engineering (hooks, rules, skills, MCP, sandbox, permissions, CLI, SDK, "
                f"plugins, or model evals)? URL: {url}"
            ),
        }

    payload = {
        "model": model,
        "input": [
            {
                "type": "text",
                "text": "New documentation URLs detected in antigravity.google/llms.txt diff:\n"
                + "\n".join(urls),
            }
        ],
        "questions": questions,
    }

    post_fn = transport if transport is not None else _post_decisions_json
    capped_retries = min(max(0, int(max_retries)), 1)
    effective_timeout = min(max(1.0, float(timeout)), DECISION2_TIMEOUT_SECONDS)

    last_error = ""
    raw_resp: dict[str, Any] | None = None
    attempts = 0
    for attempt in range(capped_retries + 1):
        attempts = attempt + 1
        try:
            raw_resp = post_fn(DECISIONS_API_URL, payload, resolved_key, effective_timeout)
            break
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt >= capped_retries:
                break

    if raw_resp is None:
        return {
            "enabled": True,
            "status": "ERROR",
            "reason": "falha apos retry dirigido (max_retries=1)",
            "model": model,
            "threshold_noul": DECISION2_NOUL_THRESHOLD,
            "low_confidence_threshold": DECISION2_LOW_CONFIDENCE_THRESHOLD,
            "items": [],
            "low_confidence_alerts": [],
            "attempts": attempts,
            "error": last_error,
        }

    answers = raw_resp.get("answers") if isinstance(raw_resp, dict) else None
    if not isinstance(answers, dict):
        return {
            "enabled": True,
            "status": "ERROR",
            "reason": "resposta invalida da Decisions API (campo answers ausente)",
            "model": model,
            "threshold_noul": DECISION2_NOUL_THRESHOLD,
            "low_confidence_threshold": DECISION2_LOW_CONFIDENCE_THRESHOLD,
            "items": [],
            "low_confidence_alerts": [],
            "attempts": attempts,
            "error": "missing_answers",
        }

    items: list[dict[str, Any]] = []
    low_conf: list[dict[str, Any]] = []

    def _safe_float(raw_val: Any, field: str) -> float:
        if isinstance(raw_val, bool) or raw_val is None:
            raise ValueError(f"invalid_{field}")
        parsed = float(raw_val)
        if not math.isfinite(parsed):
            raise ValueError(f"non_finite_{field}")
        if parsed < 0.0 or parsed > 1.0:
            raise ValueError(f"out_of_range_{field}")
        return round(parsed, 4)

    for qid, url in url_by_qid.items():
        raw_ans = answers.get(qid)
        if not isinstance(raw_ans, dict):
            return {
                "enabled": True,
                "status": "ERROR",
                "reason": "resposta invalida da Decisions API (item de resposta ausente)",
                "model": model,
                "threshold_noul": DECISION2_NOUL_THRESHOLD,
                "low_confidence_threshold": DECISION2_LOW_CONFIDENCE_THRESHOLD,
                "items": [],
                "low_confidence_alerts": [],
                "attempts": attempts,
                "error": f"invalid_answer_entry:{qid}",
            }
        try:
            noul_val = _safe_float(raw_ans.get("noul", 0.0), "noul")
            conf_val = _safe_float(raw_ans.get("confidence", 0.0), "confidence")
        except (TypeError, ValueError) as exc:
            return {
                "enabled": True,
                "status": "ERROR",
                "reason": "resposta invalida da Decisions API (valores noul/confidence invalidos)",
                "model": model,
                "threshold_noul": DECISION2_NOUL_THRESHOLD,
                "low_confidence_threshold": DECISION2_LOW_CONFIDENCE_THRESHOLD,
                "items": [],
                "low_confidence_alerts": [],
                "attempts": attempts,
                "error": f"{type(exc).__name__}: {exc}",
            }
        if noul_val >= DECISION2_NOUL_THRESHOLD:
            priority = "RELEVANT"
        elif conf_val < DECISION2_LOW_CONFIDENCE_THRESHOLD:
            priority = "UNCERTAIN"
        else:
            priority = "LOW_PRIORITY"
        entry = {
            "url": url,
            "noul": noul_val,
            "confidence": conf_val,
            "priority": priority,
        }
        items.append(entry)
        if conf_val < DECISION2_LOW_CONFIDENCE_THRESHOLD:
            low_conf.append(entry)

    return {
        "enabled": True,
        "status": "OK",
        "reason": None,
        "model": model,
        "threshold_noul": DECISION2_NOUL_THRESHOLD,
        "low_confidence_threshold": DECISION2_LOW_CONFIDENCE_THRESHOLD,
        "items": items,
        "low_confidence_alerts": low_conf,
        "attempts": attempts,
        "error": None,
    }


def render_markdown_summary(report: dict[str, Any], html_path: Path | None) -> str:
    lines = [
        f"# Radar Check CEH — {report['timestamp_utc']} (Read-Only)",
        "",
        f"- **Drift Check:** `{report['drift'].get('status', 'N/A')}`",
        f"- **Orcamento always_on:** `{report['drift'].get('checks', {}).get('always_on_budget', {}).get('total_bytes', 0)} / 22000 B`",
        f"- **Changelog comprimido:** `{report['changelog']['raw_bytes']} B -> {report['changelog']['filtered_bytes']} B ({report['changelog']['compression_pct']}%)`",
        f"- **Telemetria ({report['telemetry']['days']}d):** `{report['telemetry']['total']} eventos · p95 {report['telemetry']['p95_latency_ms']} ms · {report['telemetry']['deny']} deny`",
    ]
    if html_path:
        lines.append(f"- **Relatorio Visual HTML:** `{html_path}`")
    d2 = report.get("decision2_pregate")
    if isinstance(d2, dict) and d2.get("enabled"):
        lines.append(
            f"- **Pre-Gate Decision 2 (`{d2.get('model')}`):** `{d2.get('status')}` "
            f"(items={len(d2.get('items') or [])}, low_conf={len(d2.get('low_confidence_alerts') or [])}, "
            f"attempts={d2.get('attempts')})"
        )
    lines.extend(["", "## Achados & Decisao Humana", ""])
    for f in report["findings"]:
        lines.append(
            f"- **[{f['severity']}] {f['id']} ({f['recommended_action']}):** {f['title']} — *Beneficio:* {f['expected_benefit']}"
        )
    return "\n".join(lines)


def collect_radar_report(
    repo_root: Path,
    projects_dir: Path,
    offline: bool = False,
    max_releases: int = 2,
    days: int = 7,
    with_decision2: bool = False,
) -> dict[str, Any]:
    now = utc_now()
    now_local = local_now()
    enhancements_dir = projects_dir / "antigravity-harness-enhancements"
    baseline_path = repo_root / ".ceh" / "radar-baseline.json"
    baseline = load_baseline(baseline_path)

    changelog_data: dict[str, Any] = {
        "raw_bytes": 0,
        "filtered_bytes": 0,
        "compression_pct": 0.0,
        "surfaces": {},
    }
    llms_urls: list[str] = []
    link_checks: list[dict[str, Any]] = []

    if not offline:
        st_cl, _, cl_text = fetch_text(CHANGELOG_URL, timeout=25.0)
        if st_cl != 200 or len(cl_text) < 200_000:
            st_retry, _, cl_retry = fetch_text(CHANGELOG_URL, timeout=25.0)
            if st_retry == 200 and len(cl_retry) > len(cl_text):
                st_cl, cl_text = st_retry, cl_retry
        if st_cl == 200 and cl_text:
            changelog_data = parse_changelog(cl_text, max_releases_per_surface=max_releases)

        local_cli_raw = fetch_local_agy_changelog()
        local_cli_rels = parse_local_agy_changelog(local_cli_raw, max_releases=max_releases)
        if local_cli_rels:
            web_cli_rels = changelog_data.get("surfaces", {}).get("Antigravity CLI", [])
            web_cli_top = web_cli_rels[0]["version"] if web_cli_rels else "0.0.0"
            if _version_tuple(local_cli_rels[0]["version"]) > _version_tuple(web_cli_top):
                changelog_data.setdefault("surfaces", {})["Antigravity CLI"] = local_cli_rels
                changelog_data["raw_bytes"] = int(changelog_data.get("raw_bytes", 0)) + len(
                    local_cli_raw.encode("utf-8")
                )
                filtered_bytes = sum(
                    len(b["text"].encode("utf-8"))
                    for rels in changelog_data["surfaces"].values()
                    for rel in rels
                    for b in rel.get("relevant_bullets", [])
                )
                raw_bytes = changelog_data["raw_bytes"]
                changelog_data["filtered_bytes"] = filtered_bytes
                changelog_data["compression_pct"] = (
                    round((1.0 - (filtered_bytes / raw_bytes)) * 100.0, 2) if raw_bytes > 0 else 0.0
                )

        st_llms, _, llms_text = fetch_text(LLMS_TXT_URL, timeout=10.0)
        if st_llms == 200 and llms_text:
            llms_urls = extract_llms_urls(llms_text)

        for u in extract_research_urls(repo_root / "RESEARCH-SOURCES.md"):
            link_checks.append(check_url_status(u, timeout=6.0))

    prev_versions = baseline.get("latest_versions", {}) if isinstance(baseline, dict) else {}
    surface_deltas: dict[str, str] = {}
    for surf, rels in changelog_data.get("surfaces", {}).items():
        if not rels:
            surface_deltas[surf] = "SEM_DADOS"
        elif surf not in prev_versions:
            surface_deltas[surf] = "PRIMEIRA_EXECUCAO"
        elif rels[0]["version"] != prev_versions[surf]:
            surface_deltas[surf] = "NOVA_RELEASE"
        else:
            surface_deltas[surf] = "SEM_MUDANCA"

    prev_llms = set(baseline.get("llms_urls", [])) if isinstance(baseline, dict) else set()
    curr_llms = set(llms_urls)
    llms_diff = {
        "total": len(llms_urls),
        "added": sorted(curr_llms - prev_llms) if prev_llms else [],
        "removed": sorted(prev_llms - curr_llms) if prev_llms else [],
    }

    drift = run_drift_check(repo_root)
    telemetry = aggregate_telemetry(enhancements_dir, days=days)
    experience_triggers = parse_experience_triggers(enhancements_dir)
    bootstrap_path = enhancements_dir / "bootstrap-workstation.sh"
    mcp_0600_enforced = False
    if bootstrap_path.is_file():
        try:
            bs_txt = bootstrap_path.read_text(encoding="utf-8", errors="replace")
            mcp_0600_enforced = "mcp_config.json" in bs_txt and ("0o600" in bs_txt or "chmod 600" in bs_txt)
        except OSError:
            mcp_0600_enforced = False
    findings = build_findings(
        changelog_data,
        surface_deltas,
        llms_diff,
        link_checks,
        drift,
        telemetry,
        mcp_0600_enforced=mcp_0600_enforced,
    )

    decision2_pregate: dict[str, Any]
    if with_decision2 and not offline:
        decision2_pregate = classify_radar_urls_with_decision2(llms_diff.get("added", []))
    elif with_decision2 and offline:
        decision2_pregate = {
            "enabled": True,
            "status": "SKIPPED",
            "reason": "modo --offline ativo",
            "model": DECISION2_MODEL,
            "threshold_noul": DECISION2_NOUL_THRESHOLD,
            "low_confidence_threshold": DECISION2_LOW_CONFIDENCE_THRESHOLD,
            "items": [],
            "low_confidence_alerts": [],
            "attempts": 0,
            "error": None,
        }
    else:
        decision2_pregate = {"enabled": False, "status": "DISABLED"}

    return {
        "timestamp_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timestamp_ptbr": format_ptbr_datetime(now_local),
        "date_slug": now_local.strftime("%Y-%m-%d"),
        "date_label": now.strftime("%Y-%m-%d_%H%M%S"),
        "offline": offline,
        "changelog": changelog_data,
        "surface_deltas": surface_deltas,
        "llms": {"urls": llms_urls, "diff": llms_diff},
        "link_checks": link_checks,
        "drift": drift,
        "telemetry": telemetry,
        "experience_triggers": experience_triggers,
        "decision2_pregate": decision2_pregate,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    default_projects = Path(os.environ.get("ANTIGRAVITY_PROJECTS_DIR", str(Path.home() / "projects")))

    parser = argparse.ArgumentParser(
        description="Radar Check Read-Only — Relatorio de beneficios e evidencias para o Harness CEH"
    )
    parser.add_argument("--projects-dir", default=str(default_projects))
    parser.add_argument("--reports-dir", default=str(repo_root / "reports" / "radar"))
    parser.add_argument("--releases", type=int, default=2, help="Releases recentes por superficie")
    parser.add_argument("--days", type=int, default=7, help="Janela de dias da telemetria local")
    parser.add_argument("--offline", action="store_true", help="Nao faz chamadas HTTP externas")
    parser.add_argument("--with-decision2", action="store_true", help="Ativa pre-gate read-only Gemini Decision 2 (opt-in)")
    parser.add_argument("--no-html", action="store_true", help="Nao gera arquivo HTML em reports/radar/")
    parser.add_argument("--json", action="store_true", help="Imprime o relatorio completo em JSON")
    parser.add_argument("--save-baseline", action="store_true", help="Salva .ceh/radar-baseline.json")
    parser.add_argument("--timestamped", action="store_true", help="Usa sufixo _HHMMSS no nome do arquivo HTML")
    args = parser.parse_args(argv)

    report = collect_radar_report(
        repo_root=repo_root,
        projects_dir=Path(args.projects_dir).resolve(),
        offline=args.offline,
        max_releases=max(1, args.releases),
        days=max(1, args.days),
        with_decision2=args.with_decision2,
    )

    html_path: Path | None = None
    if not args.no_html:
        reports_dir = Path(args.reports_dir).resolve()
        reports_dir.mkdir(parents=True, exist_ok=True)
        fname = (
            f"{report['date_label']}-radar-report.html"
            if args.timestamped
            else f"{report['date_slug']}-radar-report.html"
        )
        decisions = load_decisions(reports_dir)
        decision_entry = (decisions.get("reports") or {}).get(fname)
        html_path = reports_dir / fname
        rendered_html = render_html_report(report, decision_entry=decision_entry)
        clean_html = "\n".join(line.rstrip() for line in rendered_html.splitlines()) + "\n"
        html_path.write_text(clean_html, encoding="utf-8")
        update_reports_index(reports_dir)

    if args.save_baseline:
        save_baseline(repo_root / ".ceh" / "radar-baseline.json", report)

    if args.json:
        out = dict(report)
        if html_path:
            out["html_report_path"] = str(html_path)
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(render_markdown_summary(report, html_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
