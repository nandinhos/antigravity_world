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
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

CHANGELOG_URL = "https://antigravity.google/docs/changelog.md"
LLMS_TXT_URL = "https://antigravity.google/llms.txt"
ANTIGRAVITY_RELEASES_JSON_URL = "https://antigravity.google/api/releases.json"
ANTIGRAVITY_BLOG_RSS_URL = "https://antigravity.google/blog/rss.xml"
SDK_RELEASES_ATOM_URL = "https://github.com/google-antigravity/antigravity-sdk-python/releases.atom"
USER_AGENT = "AntigravityWorld-RadarCheck/2.0 (+read-only)"
DECISIONS_API_URL = "https://generativelanguage.googleapis.com/v1beta/decisions"
DECISION2_MODEL = "gemini-decision-2"
DECISION2_NOUL_THRESHOLD = 0.70
DECISION2_LOW_CONFIDENCE_THRESHOLD = 0.75
DECISION2_MAX_RETRIES = 1
DECISION2_TIMEOUT_SECONDS = 15.0
FEED_TIMEOUT_SECONDS = 6.0
EXTERNAL_FEED_STATUSES = ("OK", "EMPTY_SUSPECT", "ERROR", "SKIPPED")
DECISION_STATUSES = ("implemented", "monitoring", "discarded")
UNKNOWN_STAGE_WARN_PCT = 15.0
UNKNOWN_STAGE_MIN_EVENTS = 50
OVERWRITE_ZERO_MIN_EVENTS = 100
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}
PARITY_UI_VER_RE = re.compile(r"ANTIGRAVITY_LS_VERSION=hub-(\d+\.\d+\.\d+)")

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


def _normalize_decision_status(raw: Any) -> str:
    val = str(raw or "").strip().lower()
    if val in DECISION_STATUSES:
        return val
    return "discarded"


def _format_decision_pills(imp_cnt: int, mon_cnt: int, disc_cnt: int) -> str:
    parts: list[str] = []
    if imp_cnt > 0 or (mon_cnt == 0 and disc_cnt == 0):
        parts.append(f'<span class="pill-imp">{imp_cnt} implementado(s)</span>')
    if mon_cnt > 0:
        parts.append(f'<span class="pill-mon">{mon_cnt} monitorando</span>')
    if disc_cnt > 0 or (imp_cnt > 0 and mon_cnt == 0):
        parts.append(f'<span class="pill-disc">{disc_cnt} descartado(s)</span>')
    return " ".join(parts)


def _drift_check_counts(drift: dict[str, Any]) -> tuple[int, int]:
    checks = drift.get("checks")
    if not isinstance(checks, dict) or not checks:
        return (0, 0)
    total = len(checks)
    passed = sum(
        1 for item in checks.values() if isinstance(item, dict) and item.get("status") == "PASS"
    )
    return (passed, total)


def _normalize_doc_url(url: str) -> str:
    clean = str(url or "").strip().rstrip("/")
    if clean.endswith(".md"):
        clean = clean[:-3]
    return clean.rstrip("/")


def parse_validated_ui_app(repo_root: Path) -> str:
    parity_path = repo_root / "PARITY-MATRIX.md"
    if not parity_path.is_file():
        return ""
    try:
        head = parity_path.read_text(encoding="utf-8", errors="replace")[:2000]
    except OSError:
        return ""
    m = PARITY_UI_VER_RE.search(head)
    return f"v{m.group(1)}" if m else ""


def parse_releases_json(raw_text: str) -> dict[str, Any]:
    data = json.loads(raw_text)
    if not isinstance(data, dict):
        raise ValueError("releases.json root must be object")
    latest_raw = data.get("latest")
    if not isinstance(latest_raw, dict):
        raise ValueError("releases.json missing latest object")
    latest: dict[str, dict[str, str]] = {}
    for prod, info in latest_raw.items():
        if not isinstance(info, dict):
            continue
        latest[str(prod)] = {
            "version": str(info.get("version") or ""),
            "date": str(info.get("date") or ""),
            "url": str(info.get("url") or ""),
        }
    return {
        "schema_version": data.get("schemaVersion"),
        "content_hash": str(data.get("contentHash") or ""),
        "latest": latest,
    }


def parse_blog_rss(raw_text: str, max_items: int = 5) -> list[dict[str, str]]:
    root = ET.fromstring(raw_text)
    items: list[dict[str, str]] = []
    for node in root.findall("./channel/item")[: max(1, max_items)]:
        items.append(
            {
                "id": str(node.findtext("guid") or node.findtext("link") or "").strip(),
                "title": str(node.findtext("title") or "").strip(),
                "url": str(node.findtext("link") or "").strip(),
                "date": str(node.findtext("pubDate") or "").strip(),
            }
        )
    return items


def parse_atom_releases(raw_text: str, max_items: int = 5) -> list[dict[str, str]]:
    root = ET.fromstring(raw_text)
    items: list[dict[str, str]] = []
    for entry in root.findall("atom:entry", ATOM_NS)[: max(1, max_items)]:
        link_el = entry.find("atom:link", ATOM_NS)
        href = str(link_el.attrib.get("href") or "").strip() if link_el is not None else ""
        title = str(entry.findtext("atom:title", default="", namespaces=ATOM_NS)).strip()
        updated = str(entry.findtext("atom:updated", default="", namespaces=ATOM_NS)).strip()
        eid = str(entry.findtext("atom:id", default="", namespaces=ATOM_NS)).strip()
        items.append(
            {
                "id": eid or title or href,
                "title": title,
                "url": href,
                "date": updated,
            }
        )
    return items


def _fetch_text_once_retry(url: str, timeout: float = FEED_TIMEOUT_SECONDS) -> tuple[int, str, str]:
    status, final_url, body = fetch_text(url, timeout=timeout)
    if status == 200 and body:
        return status, final_url, body
    return fetch_text(url, timeout=timeout)


def collect_native_feeds(
    *,
    timeout: float = FEED_TIMEOUT_SECONDS,
    fetcher: Any | None = None,
    prev_markers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Sonda feeds oficiais gratuitos (stdlib, max_retries=1, fallback gracioso)."""
    fn = fetcher if fetcher is not None else _fetch_text_once_retry
    prev = prev_markers or {}
    out: dict[str, Any] = {}

    specs = (
        ("antigravity-api-releases", ANTIGRAVITY_RELEASES_JSON_URL, "json"),
        ("antigravity-blog-rss", ANTIGRAVITY_BLOG_RSS_URL, "rss"),
        ("github-antigravity-sdk-python", SDK_RELEASES_ATOM_URL, "atom"),
    )
    for sid, url, kind in specs:
        try:
            st, _, body = fn(url, timeout)
            if st != 200 or not body:
                out[sid] = {
                    "source_id": sid,
                    "url": url,
                    "method": "stdlib_http",
                    "status": "ERROR",
                    "latest_marker": "",
                    "items": [],
                    "latest": {},
                    "error": f"HTTP {st}",
                }
                continue

            if kind == "json":
                parsed = parse_releases_json(body)
                marker = parsed["content_hash"] or json.dumps(
                    {k: v.get("version") for k, v in sorted(parsed["latest"].items())},
                    sort_keys=True,
                )
                status = "OK" if parsed["latest"] else ("EMPTY_SUSPECT" if sid in prev else "ERROR")
                out[sid] = {
                    "source_id": sid,
                    "url": url,
                    "method": "stdlib_json",
                    "status": status,
                    "latest_marker": marker,
                    "items": [],
                    "latest": parsed["latest"],
                    "error": None if status == "OK" else "empty_latest",
                }
            elif kind == "rss":
                items = parse_blog_rss(body, max_items=5)
                marker = items[0]["id"] or items[0]["url"] if items else ""
                status = "OK" if items else ("EMPTY_SUSPECT" if sid in prev else "ERROR")
                out[sid] = {
                    "source_id": sid,
                    "url": url,
                    "method": "stdlib_rss",
                    "status": status,
                    "latest_marker": marker,
                    "items": items,
                    "latest": {},
                    "error": None if status == "OK" else "empty_rss",
                }
            else:
                items = parse_atom_releases(body, max_items=5)
                marker = items[0]["title"] or items[0]["id"] if items else ""
                status = "OK" if items else ("EMPTY_SUSPECT" if sid in prev else "ERROR")
                out[sid] = {
                    "source_id": sid,
                    "url": url,
                    "method": "stdlib_atom",
                    "status": status,
                    "latest_marker": marker,
                    "items": items,
                    "latest": {},
                    "error": None if status == "OK" else "empty_atom",
                }
        except (ET.ParseError, json.JSONDecodeError, ValueError, TypeError, OSError) as exc:
            out[sid] = {
                "source_id": sid,
                "url": url,
                "method": f"stdlib_{kind}",
                "status": "ERROR",
                "latest_marker": "",
                "items": [],
                "latest": {},
                "error": f"{type(exc).__name__}: {exc}",
            }
    return out


def load_external_feed(
    feed_path: Path | None,
    prev_markers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Carrega e valida envelope JSON externo (ex.: Firecrawl/Alexandria)."""
    if feed_path is None:
        return {
            "enabled": False,
            "status": "DISABLED",
            "path": None,
            "collector": None,
            "credits": None,
            "sources": [],
            "error": None,
        }

    prev = prev_markers or {}
    if not feed_path.is_file():
        return {
            "enabled": True,
            "status": "ERROR",
            "path": str(feed_path),
            "collector": None,
            "credits": None,
            "sources": [],
            "error": f"arquivo nao encontrado: {feed_path}",
        }

    try:
        raw = json.loads(feed_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "enabled": True,
            "status": "ERROR",
            "path": str(feed_path),
            "collector": None,
            "credits": None,
            "sources": [],
            "error": f"{type(exc).__name__}: {exc}",
        }

    if not isinstance(raw, dict) or not isinstance(raw.get("sources"), list):
        return {
            "enabled": True,
            "status": "ERROR",
            "path": str(feed_path),
            "collector": None,
            "credits": None,
            "sources": [],
            "error": "schema invalido: campo sources (lista) obrigatorio",
        }

    sources: list[dict[str, Any]] = []
    has_suspect = False
    has_error = False
    for entry in raw["sources"]:
        if not isinstance(entry, dict):
            has_error = True
            sources.append(
                {
                    "source_id": "invalid_entry",
                    "url": "",
                    "method": "unknown",
                    "status": "ERROR",
                    "latest_marker": "",
                    "items": [],
                    "verification_note": "item de sources nao e objeto JSON",
                }
            )
            continue

        sid = str(entry.get("source_id") or "").strip() or "unnamed_source"
        raw_status = str(entry.get("status") or "").strip().upper()
        status = raw_status if raw_status in EXTERNAL_FEED_STATUSES else "ERROR"
        items_raw = entry.get("items")
        items = [it for it in items_raw if isinstance(it, dict)] if isinstance(items_raw, list) else []
        marker = str(entry.get("latest_marker") or "").strip()
        note = str(entry.get("verification_note") or "").strip()

        # Regra anti-falso-vazio: OK com lista vazia exige contraprova explicita e nao pode apagar marker previo.
        if status == "OK" and not items and (sid in prev or not note):
            status = "EMPTY_SUSPECT"
            note = note or "promovido automaticamente para EMPTY_SUSPECT (items vazio sem contraprova)"

        if status == "EMPTY_SUSPECT":
            has_suspect = True
        elif status == "ERROR":
            has_error = True

        sources.append(
            {
                "source_id": sid,
                "url": str(entry.get("url") or "").strip(),
                "method": str(entry.get("method") or "external").strip(),
                "status": status,
                "latest_marker": marker,
                "items": [
                    {
                        "id": str(it.get("id") or "").strip(),
                        "date": str(it.get("date") or "").strip(),
                        "title": str(it.get("title") or "").strip(),
                        "url": str(it.get("url") or "").strip(),
                        "relevance_hint": str(it.get("relevance_hint") or "").strip(),
                    }
                    for it in items
                ],
                "verification_note": note,
            }
        )

    overall = "EMPTY_SUSPECT" if has_suspect else ("ERROR" if has_error else "OK")
    credits = raw.get("credits") if isinstance(raw.get("credits"), dict) else None
    return {
        "enabled": True,
        "status": overall,
        "path": str(feed_path),
        "collector": str(raw.get("collector") or "external"),
        "collected_at": str(raw.get("collected_at") or ""),
        "credits": credits,
        "sources": sources,
        "error": None,
    }


def find_triage_pending(reports_dir: Path) -> list[str]:
    """Lista relatorios visiveis sem entrada com topics em decisions.json."""
    if not reports_dir.is_dir():
        return []
    decisions = load_decisions(reports_dir)
    hidden_set = set(decisions.get("hidden_files") or [])
    reports_meta = decisions.get("reports") or {}
    pending: list[str] = []
    for p in sorted(reports_dir.glob("*-radar-report.html"), key=lambda fp: fp.name, reverse=True):
        if not p.is_file() or p.name in hidden_set:
            continue
        meta = reports_meta.get(p.name)
        topics = meta.get("topics") if isinstance(meta, dict) else None
        if not isinstance(topics, list) or not topics:
            pending.append(p.name)
    return pending


def save_baseline(baseline_path: Path, report: dict[str, Any]) -> None:
    baseline_path.parent.mkdir(parents=True, exist_ok=True)
    prev = load_baseline(baseline_path)
    latest_versions: dict[str, str] = {}
    for surf, rels in report.get("changelog", {}).get("surfaces", {}).items():
        if rels:
            latest_versions[surf] = rels[0]["version"]

    # Preserva marcadores anteriores e so sobrescreve quando status == OK e marker nao-vazio.
    external_markers: dict[str, str] = {}
    prev_markers = prev.get("external_markers") if isinstance(prev.get("external_markers"), dict) else {}
    for k, v in prev_markers.items():
        if isinstance(k, str) and isinstance(v, str) and v.strip():
            external_markers[k] = v.strip()

    for sid, src in (report.get("native_feeds") or {}).items():
        if isinstance(src, dict) and src.get("status") == "OK" and src.get("latest_marker"):
            external_markers[str(sid)] = str(src["latest_marker"]).strip()

    ext = report.get("external_feed") or {}
    if isinstance(ext, dict) and ext.get("enabled"):
        for src in ext.get("sources") or []:
            if isinstance(src, dict) and src.get("status") == "OK" and src.get("latest_marker"):
                external_markers[str(src["source_id"])] = str(src["latest_marker"]).strip()

    payload = {
        "schema_version": 2,
        "saved_at": report["timestamp_utc"],
        "latest_versions": latest_versions,
        "cli_versions": report.get("cli_versions") or {},
        "validated_ui_app": report.get("validated_ui_app") or str(prev.get("validated_ui_app") or ""),
        "llms_urls": report.get("llms", {}).get("urls", []),
        "external_markers": external_markers,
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
    *,
    research_urls: list[str] | None = None,
    cli_versions: dict[str, str] | None = None,
    validated_ui_app: str = "",
    native_feeds: dict[str, Any] | None = None,
    external_feed: dict[str, Any] | None = None,
    prev_external_markers: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Motor deterministico dinamico de beneficios, evidencias e recomendacoes."""
    findings: list[dict[str, Any]] = []
    fid = 1
    drift_pass, drift_total = _drift_check_counts(drift)
    drift_ratio = f"{drift_pass}/{drift_total}" if drift_total > 0 else "N/A"
    prev_markers = prev_external_markers or {}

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
            evidence_detail=f"scripts/drift-check.sh --json retornou status={drift.get('status')} ({drift_ratio} checks PASS)",
            evidence_url="./scripts/drift-check.sh",
            expected_benefit=f"Restaurar invariante {drift_total}/{drift_total} antes de qualquer nova mudanca no harness."
            if drift_total > 0
            else "Restaurar invariantes locais antes de qualquer nova mudanca no harness.",
            cost_and_risk="Custo 0 B always_on; risco alto se ignorado (regressao silenciosa).",
            recommended_action="CORRIGIR_DRIFT",
            next_step="Executar ./scripts/drift-check.sh e corrigir checks com status FAIL.",
        )

    budget = drift.get("checks", {}).get("always_on_budget", {})
    total_b = int(budget.get("total_bytes") or 0)
    limit_b = int(budget.get("limit_bytes") or 22000)
    if budget and limit_b > 0 and (total_b / limit_b) >= 0.95:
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

    # 2. Analise dinamica das releases mais recentes do changelog (apenas quando ha NOVA_RELEASE)
    app_rels = changelog.get("surfaces", {}).get("Antigravity App", [])
    app_is_new = surface_deltas.get("Antigravity App") == "NOVA_RELEASE"
    app_latest_ver = app_rels[0]["version"] if app_rels else ""
    app_text = ""
    if app_rels and app_is_new:
        latest_app = app_rels[0]
        app_text = " ".join(b["text"].lower() for b in latest_app.get("relevant_bullets", []))
        if "hooks.json" in app_text or "agent plugins 1.1.0" in app_text:
            add_finding(
                severity="ALTA",
                category="PARIDADE_SUPERFICIE",
                title=f"Antigravity App {latest_app['version']} habilita Agent Plugins 1.1.0 + hooks.json portaveis",
                evidence_detail=f"Antigravity App {latest_app['version']} ({latest_app['date']}): suporte a hooks.json e MCP 1.1.0 no Desktop App.",
                evidence_url=CHANGELOG_URL,
                expected_benefit="Fechar lacuna de paridade do ecossistema e reduzir divergencia com bootstrap imperativo.",
                cost_and_risk="0 B em always_on; requer validacao isolada via probe parity antes de alterar Empacotamento.",
                recommended_action="ATUALIZAR_PARIDADE",
                next_step="Testar plugin CEH no Antigravity Desktop App e atualizar PARITY-MATRIX.md + ADR-003.",
            )

        if "opentelemetry" in app_text:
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

        if "permission" in app_text and "sandbox" in app_text:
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
    cli_is_new = surface_deltas.get("Antigravity CLI") == "NOVA_RELEASE"
    cli_latest_ver = cli_rels[0]["version"] if cli_rels else ""
    cli_recent_text = (
        " ".join(b["text"].lower() for rel in cli_rels[:2] for b in rel.get("relevant_bullets", []))
        if cli_is_new
        else ""
    )

    if cli_is_new and "mcp_config.json" in cli_recent_text and "0600" in cli_recent_text:
        if mcp_0600_enforced:
            add_finding(
                severity="BAIXA",
                category="SEGURANCA_GUARDRAILS",
                title=f"Provisionamento mcp_config.json alinhado a 0600 (CLI {cli_latest_ver} + bootstrap-workstation.sh)",
                evidence_detail="bootstrap-workstation.sh aplica chmod 0600 em ~/.gemini/config/mcp_config.json, alinhado a security-policy.md.",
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
                title=f"CLI {cli_latest_ver} endurece mcp_config.json para 0600 (gap em bootstrap-workstation.sh)",
                evidence_detail=f"CLI {cli_latest_ver} grava mcp_config.json com permissao 0600; enhancements/bootstrap-workstation.sh nao contem chmod 0600.",
                evidence_url="../antigravity-harness-enhancements/bootstrap-workstation.sh",
                expected_benefit="Alinhar provisionamento do Harness ao padrao 0600 nativo e a security-policy.md do CEH.",
                cost_and_risk="0 B em always_on; patch cirurgico de 1 linha (os.chmod 0o600) em bootstrap-workstation.sh.",
                recommended_action="ABRIR_PROPOSTA_PROPOSE",
                next_step="Se aprovado: adicionar os.chmod(mcp_file, 0o600) em bootstrap-workstation.sh e validar com drift-check.",
            )

    if (cli_is_new and "pretooluse" in cli_recent_text and "decision" in cli_recent_text) or (
        app_is_new and "hook notice" in app_text
    ):
        add_finding(
            severity="BAIXA",
            category="SEGURANCA_GUARDRAILS",
            title=f"Runtime corrige PreToolUse sem decision (CLI {cli_latest_ver or 'N/A'}) e hook notice (App {app_latest_ver or 'N/A'})",
            evidence_detail="Hooks PreToolUse omitindo decision e avisos visuais de hook corrigidos no runtime; hooks_dispatcher.py ja emite decision explicito em todos os Elos.",
            evidence_url="../antigravity-harness-enhancements/hooks/hooks_dispatcher.py",
            expected_benefit="Maior estabilidade e zero falso bloqueio no Elo 3 (overwrite) e UI Desktop.",
            cost_and_risk="Zero codigo e 0 B em always_on.",
            recommended_action="MONITORAR",
            next_step="Manter contrato explicito atual em hooks_dispatcher.py.",
        )

    if (cli_is_new and "20,000-token" in cli_recent_text) or (app_is_new and "plugin upgrades" in app_text):
        budget_label = f"{total_b:,} / {limit_b:,} B".replace(",", ".") if budget else "N/A"
        add_finding(
            severity="BAIXA",
            category="OPORTUNIDADE_ANTI_OVER_SCAFFOLDING",
            title=f"Budget 20k tokens / upgrades de plugins (CLI {cli_latest_ver or 'N/A'} · App {app_latest_ver or 'N/A'})",
            evidence_detail=f"Skills built-in isentas do budget de usuario e upgrades de plugin preservam hooks; always_on medido agora em {budget_label}.",
            evidence_url="./PARITY-MATRIX.md",
            expected_benefit="Evita truncamento precoce do catalogo de skills customizadas e desativacao acidental em updates.",
            cost_and_risk="Zero codigo e 0 B em always_on.",
            recommended_action="MONITORAR",
            next_step="Manter regras always_on atuais; revisar somente se o budget subir acima de 95%.",
        )

    if cli_is_new and ("execution-hijacking" in cli_recent_text or "symlink" in cli_recent_text):
        add_finding(
            severity="BAIXA",
            category="OPORTUNIDADE_ANTI_OVER_SCAFFOLDING",
            title=f"Hardening nativo contra env-hijack e bypass por symlink (CLI {cli_latest_ver}) vs camadas do Harness",
            evidence_detail="Runtime reforcado contra variaveis sensiveis e loops de symlink; complementar a topologia DEV/HML/PRD (safety-gate.py), -maxdepth + killpg (OPT-002) e compressao rtk (HOOK-OPT-03).",
            evidence_url="../antigravity-harness-enhancements/EXPERIENCE.md",
            expected_benefit="Defesa em profundidade gratuita do runtime sem invalidar nenhum gatilho de EXPERIENCE.md.",
            cost_and_risk="Zero aposentadoria neste ciclo (evita regressao de protecao por ambiente e economia de tokens).",
            recommended_action="MONITORAR",
            next_step="Manter Elos 1, 1.5, 2 e 3 ativos sem alteracao.",
        )

    # Gap de versao UI Desktop validada vs App upstream
    if validated_ui_app and app_latest_ver and _version_tuple(app_latest_ver) > _version_tuple(validated_ui_app):
        add_finding(
            severity="BAIXA",
            category="PARIDADE_SUPERFICIE",
            title=f"UI Desktop validada ({validated_ui_app}) atras do App upstream ({app_latest_ver})",
            evidence_detail=f"PARITY-MATRIX.md registra validacao local em hub-{validated_ui_app.lstrip('v')}, enquanto changelog aponta {app_latest_ver}.",
            evidence_url="./PARITY-MATRIX.md",
            expected_benefit="Evitar assumir paridade local de UI em versao ainda nao aberta na maquina.",
            cost_and_risk="0 B em always_on; exige apenas checagem manual rapida no Desktop 2.0.",
            recommended_action="ATUALIZAR_PARIDADE",
            next_step=f"Validar checklist ADR-003 ao atualizar o Desktop App para {app_latest_ver}.",
        )

    # Novas releases detectadas contra baseline em qualquer superficie
    new_surfaces = [s for s, st in surface_deltas.items() if st == "NOVA_RELEASE"]
    if new_surfaces:
        parts: list[str] = []
        if app_latest_ver:
            parts.append(f"App {app_latest_ver}")
        if cli_versions and (cli_versions.get("local") or cli_versions.get("web")):
            local_v = cli_versions.get("local") or "N/A"
            web_v = cli_versions.get("web") or "N/A"
            parts.append(f"CLI local {local_v} / web {web_v}")
        elif cli_latest_ver:
            parts.append(f"CLI {cli_latest_ver}")
        version_summary = " · ".join(parts) if parts else ", ".join(new_surfaces)
        add_finding(
            severity="MEDIA",
            category="PARIDADE_SUPERFICIE",
            title=f"Novas versoes detectadas desde o baseline: {', '.join(new_surfaces)}",
            evidence_detail=f"Comparacao de versoes de topo contra .ceh/radar-baseline.json ({version_summary})",
            evidence_url=CHANGELOG_URL,
            expected_benefit="Manter o harness sincronizado com releases oficiais antes que surja drift.",
            cost_and_risk="Baixo (somente leitura ate voce decidir abrir proposta).",
            recommended_action="ATUALIZAR_PARIDADE",
            next_step=f"Apos triagem, atualizar PARITY-MATRIX.md ({version_summary}) e rodar ./scripts/radar-check.py --no-html --save-baseline.",
        )

    # 3. Link Rot e Redirects em RESEARCH-SOURCES.md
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

    redirected_links = [lk for lk in link_checks if lk.get("ok") and lk.get("redirected")]
    if redirected_links:
        red_str = ", ".join(f"{r['url']} -> {r['final_url']}" for r in redirected_links[:3])
        add_finding(
            severity="BAIXA",
            category="LINK_ROT",
            title=f"{len(redirected_links)} link(s) em RESEARCH-SOURCES.md redirecionando",
            evidence_detail=red_str,
            evidence_url="./RESEARCH-SOURCES.md",
            expected_benefit="Reduzir saltos HTTP e manter rotas canonicas atualizadas.",
            cost_and_risk="0 B em always_on; atualizacao opcional de documentacao.",
            recommended_action="MONITORAR",
            next_step="Promover para rota final se o redirect for permanente.",
        )

    # 4. Diff em llms.txt (added e removed cruzados com RESEARCH-SOURCES.md)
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

    removed_llms = llms_diff.get("removed", [])
    if removed_llms:
        norm_research = {_normalize_doc_url(u) for u in (research_urls or [])}
        impacted = [u for u in removed_llms if _normalize_doc_url(u) in norm_research]
        sev = "MEDIA" if impacted else "BAIXA"
        act = "ATUALIZAR_PARIDADE" if impacted else "MONITORAR"
        detail = ", ".join(removed_llms[:6])
        if impacted:
            detail = f"Impacta RESEARCH-SOURCES.md: {', '.join(impacted[:4])} | Removidas: {detail}"
        add_finding(
            severity=sev,
            category="LINK_ROT" if impacted else "PARIDADE_SUPERFICIE",
            title=f"{len(removed_llms)} pagina(s) removida(s) de antigravity.google/llms.txt",
            evidence_detail=detail,
            evidence_url=LLMS_TXT_URL,
            expected_benefit="Detectar depreciacoes ou realocacoes de documentacao oficial antes de gerar link rot.",
            cost_and_risk="0 B em always_on.",
            recommended_action=act,
            next_step="Checar redirect HTTP das URLs impactadas e atualizar RESEARCH-SOURCES*.md."
            if impacted
            else "Acompanhar se paginas removidas foram consolidados no hub de docs.",
        )

    # 5. Feeds nativos gratuitos (blog RSS, releases.json, GitHub SDK Atom)
    for sid, src in (native_feeds or {}).items():
        if not isinstance(src, dict):
            continue
        st = src.get("status")
        if st in ("EMPTY_SUSPECT", "ERROR"):
            add_finding(
                severity="MEDIA" if st == "EMPTY_SUSPECT" else "BAIXA",
                category="FONTE_EXTERNA_SUSPEITA",
                title=f"Feed nativo {sid} retornou {st}",
                evidence_detail=f"{src.get('url')} ({src.get('error') or 'sem itens'})",
                evidence_url=str(src.get("url") or LLMS_TXT_URL),
                expected_benefit="Evitar falso negativo silencioso em monitoramento gratuito.",
                cost_and_risk="0 credito; fallback nao bloqueia execucao local.",
                recommended_action="VERIFICAR_FONTE",
                next_step="Validar URL/parser ou recorrer a contraprova via Firecrawl.",
            )
        elif st == "OK" and sid in prev_markers and src.get("latest_marker") and src["latest_marker"] != prev_markers[sid]:
            top_item = (src.get("items") or [{}])[0] if src.get("items") else {}
            detail = (
                f"Novo marcador {src['latest_marker']} (anterior {prev_markers[sid]})"
                + (f" — {top_item.get('title')}" if top_item.get("title") else "")
            )
            add_finding(
                severity="MEDIA" if sid != "antigravity-blog-rss" else "BAIXA",
                category="PARIDADE_SUPERFICIE",
                title=f"Atualizacao detectada no feed gratuito {sid}",
                evidence_detail=detail,
                evidence_url=str(top_item.get("url") or src.get("url") or CHANGELOG_URL),
                expected_benefit="Capturar novidades oficiais de SDK/blog/releases com custo zero de Firecrawl.",
                cost_and_risk="0 credito e 0 B em always_on.",
                recommended_action="ATUALIZAR_PARIDADE" if sid != "antigravity-blog-rss" else "MONITORAR",
                next_step="Avaliar impacto e salvar --save-baseline apos triagem.",
            )

    # 6. Envelope externo (--external-feed: Firecrawl / Alexandria)
    if isinstance(external_feed, dict) and external_feed.get("enabled"):
        if external_feed.get("error"):
            add_finding(
                severity="BAIXA",
                category="FONTE_EXTERNA_SUSPEITA",
                title="Envelope --external-feed invalido ou ausente",
                evidence_detail=str(external_feed.get("error")),
                evidence_url=str(external_feed.get("path") or "./reports/radar/firecrawl-ingestion-plan.md"),
                expected_benefit="Garantir que dados externos nao sejam descartados silenciosamente.",
                cost_and_risk="0 B em always_on; relatorio local continua integro.",
                recommended_action="VERIFICAR_FONTE",
                next_step="Corrigir caminho/JSON conforme schema em firecrawl-ingestion-plan.md.",
            )
        for src in external_feed.get("sources") or []:
            sid = str(src.get("source_id") or "")
            st = src.get("status")
            note = str(src.get("verification_note") or "")
            if st == "EMPTY_SUSPECT":
                add_finding(
                    severity="MEDIA",
                    category="FONTE_EXTERNA_SUSPEITA",
                    title=f"Fonte externa {sid} marcada como EMPTY_SUSPECT (anti-falso-vazio)",
                    evidence_detail=f"{note or 'Lista vazia sem contraprova'}; marcador previo preservado ({prev_markers.get(sid, 'N/A')}).",
                    evidence_url=str(src.get("url") or "./reports/radar/firecrawl-ingestion-plan.md"),
                    expected_benefit="Impedir que falhas silenciosas de conectores (ex.: count: 0 com HTTP 200) escondam releases.",
                    cost_and_risk="0 B em always_on; exige contraprova secundaria antes de confiar.",
                    recommended_action="VERIFICAR_FONTE",
                    next_step="Confirmar via releases.atom ou firecrawl_search (categories=['developer']).",
                )
            elif st == "ERROR":
                add_finding(
                    severity="BAIXA",
                    category="FONTE_EXTERNA_SUSPEITA",
                    title=f"Fonte externa {sid} retornou ERROR",
                    evidence_detail=note or "Erro reportado pelo coletor externo.",
                    evidence_url=str(src.get("url") or "./reports/radar/firecrawl-ingestion-plan.md"),
                    expected_benefit="Manter visibilidade de falhas na camada Firecrawl/Alexandria.",
                    cost_and_risk="0 B em always_on.",
                    recommended_action="VERIFICAR_FONTE",
                    next_step="Aplicar retry unico (max_retries=1) ou registrar como UNKNOWN.",
                )
            elif st == "OK" and sid in prev_markers and src.get("latest_marker") and src["latest_marker"] != prev_markers[sid]:
                add_finding(
                    severity="MEDIA",
                    category="PARIDADE_SUPERFICIE",
                    title=f"Novidade externa detectada em {sid}: {src['latest_marker']}",
                    evidence_detail=f"Anterior: {prev_markers[sid]} | {note}",
                    evidence_url=str(src.get("url") or "./reports/radar/firecrawl-ingestion-plan.md"),
                    expected_benefit="Consolidar achados externos fora de antigravity.google no mesmo relatorio.",
                    cost_and_risk="0 B em always_on.",
                    recommended_action="ATUALIZAR_PARIDADE",
                    next_step="Avaliar impacto e incluir na triagem em decisions.json.",
                )

    # 7. Telemetria local 7d (deny, p95, unknown stage, zero overwrite)
    if telemetry.get("available") and telemetry.get("total", 0) > 0:
        total_ev = int(telemetry["total"])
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

        unknown_cnt = int((telemetry.get("stages") or {}).get("unknown") or 0)
        unknown_pct = (unknown_cnt / total_ev) * 100.0
        if total_ev >= UNKNOWN_STAGE_MIN_EVENTS and unknown_pct >= UNKNOWN_STAGE_WARN_PCT:
            add_finding(
                severity="BAIXA",
                category="OBSERVABILIDADE_TELEMETRIA",
                title=f"Telemetria 7d com {unknown_pct:.1f}% dos eventos em stage=unknown ({unknown_cnt}/{total_ev})",
                evidence_detail="Lacuna de instrumentacao de estagio dificulta auditar qual Elo processou cada chamada.",
                evidence_url="../antigravity-harness-enhancements/telemetry/runs/",
                expected_benefit="Melhorar visibilidade por Elo em hooks_dispatcher.py sem alterar politicas de seguranca.",
                cost_and_risk="0 B em always_on; ajuste opcional apenas em enhancements.",
                recommended_action="MONITORAR",
                next_step="Inspecionar origem dos registros sem campo stage quando for evoluir telemetria.",
            )

        if total_ev >= OVERWRITE_ZERO_MIN_EVENTS and int(telemetry.get("overwrite") or 0) == 0:
            add_finding(
                severity="BAIXA",
                category="OBSERVABILIDADE_TELEMETRIA",
                title=f"Telemetria 7d registra 0 eventos overwrite em {total_ev} chamadas",
                evidence_detail="Pode indicar ausencia de comandos elegiveis para RTK/Elo 3 ou mudanca na rotulagem de decision.",
                evidence_url="../antigravity-harness-enhancements/telemetry/runs/",
                expected_benefit="Confirmar que a compressao RTK (HOOK-OPT-03) continua registrando reescritas quando acionada.",
                cost_and_risk="0 B em always_on.",
                recommended_action="MONITORAR",
                next_step="Conferir amostragem de eventos elo3_1/elo3_3 em telemetry/runs/.",
            )

    if not findings:
        add_finding(
            severity="BAIXA",
            category="SAUDE_LOCAL_DRIFT",
            title="Nenhum desvio critico ou acao urgente detectada",
            evidence_detail=f"Drift {drift_ratio}, links saudaveis e sem anomalias criticas na telemetria local.",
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

    drift_pass, drift_total = _drift_check_counts(drift)
    drift_sub = f"{drift_total} invariantes do ecossistema" if drift_total > 0 else "drift-check.sh"
    cli_versions = report.get("cli_versions") or {}
    llms_diff = (report.get("llms") or {}).get("diff") or {}

    decisions_section_html = ""
    if decision_entry and isinstance(decision_entry.get("topics"), list) and decision_entry["topics"]:
        topics = decision_entry["topics"]
        imp_cnt = sum(1 for t in topics if _normalize_decision_status(t.get("status")) == "implemented")
        mon_cnt = sum(1 for t in topics if _normalize_decision_status(t.get("status")) == "monitoring")
        disc_cnt = sum(1 for t in topics if _normalize_decision_status(t.get("status")) == "discarded")
        topic_cards: list[str] = []
        for t in topics:
            st = _normalize_decision_status(t.get("status"))
            if st == "implemented":
                cls, badge_cls, default_lbl = "topic-implemented", "badge-imp", "IMPLEMENTADO"
            elif st == "monitoring":
                cls, badge_cls, default_lbl = "topic-monitoring", "badge-mon", "MONITORANDO"
            else:
                cls, badge_cls, default_lbl = "topic-discarded", "badge-disc", "DESCARTADO"
            topic_cards.append(
                f"""
                <article class="topic-card {cls}">
                  <div class="topic-head">
                    <span class="badge {badge_cls}">{esc(t.get('status_label') or default_lbl)}</span>
                    <code>{esc(t.get('id', ''))}</code>
                  </div>
                  <h3>{esc(t.get('title', ''))}</h3>
                  <p class="topic-summary">{esc(t.get('summary', ''))}</p>
                  <div class="topic-evidence">{esc(t.get('evidence', ''))}</div>
                </article>
                """
            )
        header_stats = f"{imp_cnt} implementado(s)"
        if mon_cnt > 0:
            header_stats += f" · {mon_cnt} monitorando"
        header_stats += f" · {disc_cnt} descartado(s)"
        decisions_section_html = f"""
    <section class="section">
      <div class="section-head">
        <h2>0. Decisoes Humanas do Ciclo (Implementado / Monitorando / Descartado)</h2>
        <span>{header_stats}</span>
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
        extra_meta = ""
        if surf == "Antigravity CLI" and (cli_versions.get("local") or cli_versions.get("web")):
            extra_meta = f' · <code>local={esc(cli_versions.get("local") or "N/A")}</code> / <code>web={esc(cli_versions.get("web") or "N/A")}</code>'
        surface_cards_html.append(
            f"""
            <div class="surface-card">
              <div class="surface-head">
                <h4>{esc(surf)}</h4>
                <span class="badge badge-neutral">{esc(latest['version'])} · {esc(delta_tag)}</span>
              </div>
              <div class="surface-sub">{esc(latest['date'])} — {esc(latest['headline'] or 'Release oficial')}{extra_meta}</div>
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

    llms_removed_list = llms_diff.get("removed") or []
    llms_removed_html = ""
    if llms_removed_list:
        rem_items = "".join(f"<li><code>{esc(u)}</code></li>" for u in llms_removed_list[:15])
        llms_removed_html = f"""
      <div style="margin-top:14px">
        <h3>URLs removidas de <code>llms.txt</code> ({len(llms_removed_list)})</h3>
        <ul class="bullet-list">{rem_items}</ul>
      </div>"""

    feed_rows: list[str] = []
    for sid, src in (report.get("native_feeds") or {}).items():
        if not isinstance(src, dict):
            continue
        st = str(src.get("status") or "UNKNOWN")
        bcls = "sev-low" if st == "OK" else ("sev-med" if st == "EMPTY_SUSPECT" else "sev-high")
        feed_rows.append(
            f"<tr><td><code>{esc(sid)}</code></td><td>{esc(src.get('method'))}</td>"
            f"<td><span class='badge {bcls}'>{esc(st)}</span></td>"
            f"<td>{esc(src.get('latest_marker') or src.get('error') or 'N/A')}</td></tr>"
        )
    ext_feed = report.get("external_feed") or {}
    if isinstance(ext_feed, dict) and ext_feed.get("enabled"):
        if ext_feed.get("error"):
            feed_rows.append(
                f"<tr><td><code>external-feed</code></td><td>envelope</td>"
                f"<td><span class='badge sev-high'>ERROR</span></td>"
                f"<td>{esc(ext_feed.get('error'))}</td></tr>"
            )
        for src in ext_feed.get("sources") or []:
            st = str(src.get("status") or "UNKNOWN")
            bcls = "sev-low" if st == "OK" else ("sev-med" if st == "EMPTY_SUSPECT" else "sev-high")
            feed_rows.append(
                f"<tr><td><code>{esc(src.get('source_id'))}</code></td><td>{esc(src.get('method'))}</td>"
                f"<td><span class='badge {bcls}'>{esc(st)}</span></td>"
                f"<td>{esc(src.get('latest_marker') or src.get('verification_note') or 'N/A')}</td></tr>"
            )
    feeds_section_html = ""
    if feed_rows:
        feeds_section_html = f"""
    <section class="section">
      <div class="section-head">
        <h2>5. Feeds Nativos Gratuitos &amp; Fontes Externas (Anti-Falso-Vazio)</h2>
        <span>stdlib RSS/JSON/Atom + --external-feed (Firecrawl)</span>
      </div>
      <table>
        <thead><tr><th>Fonte</th><th>Metodo</th><th>Status</th><th>Marcador / Nota</th></tr></thead>
        <tbody>{''.join(feed_rows)}</tbody>
      </table>
    </section>"""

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
    .topic-monitoring {{ background: #eff6ff; border-color: #93c5fd; border-left-color: #2563eb; color: #1e3a8a; }}
    .topic-discarded {{ background: #f4f4f5; border-color: #d4d4d8; border-left-color: #a1a1aa; color: #71717a; }}
    .topic-head {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 6px; }}
    .badge-imp {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
    .badge-mon {{ background: #dbeafe; color: #1d4ed8; border: 1px solid #93c5fd; }}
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
          <div class="kpi-sub">{esc(drift_sub)}</div>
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
      </div>{llms_removed_html}
    </section>

    {feeds_section_html}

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
        grp_mon = 0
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
            imp_cnt = sum(1 for t in topics if _normalize_decision_status(t.get("status")) == "implemented")
            mon_cnt = sum(1 for t in topics if _normalize_decision_status(t.get("status")) == "monitoring")
            disc_cnt = sum(1 for t in topics if _normalize_decision_status(t.get("status")) == "discarded")
            grp_imp += imp_cnt
            grp_mon += mon_cnt
            grp_disc += disc_cnt

            status_badges = (
                _format_decision_pills(imp_cnt, mon_cnt, disc_cnt)
                if topics
                else '<span class="pill-neutral">Sem triagem</span>'
            )

            topic_cards: list[str] = []
            for t in topics:
                st = _normalize_decision_status(t.get("status"))
                if st == "implemented":
                    cls, badge_cls, default_lbl = "topic-implemented", "pill-imp", "IMPLEMENTADO"
                elif st == "monitoring":
                    cls, badge_cls, default_lbl = "topic-monitoring", "pill-mon", "MONITORANDO"
                else:
                    cls, badge_cls, default_lbl = "topic-discarded", "pill-disc", "DESCARTADO"
                topic_cards.append(
                    f"""
                    <div class="topic-card {cls}">
                      <div class="topic-head">
                        <span class="{badge_cls}">{esc(t.get('status_label') or default_lbl)}</span>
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
                  {_format_decision_pills(grp_imp, grp_mon, grp_disc)}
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
    .pill-mon {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 800; background: #dbeafe; color: #1d4ed8; border: 1px solid #93c5fd; white-space: nowrap; }}
    .pill-disc {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 800; background: #f4f4f5; color: #71717a; border: 1px solid #d4d4d8; white-space: nowrap; }}
    .pill-neutral {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; background: #f4f4f5; color: #52525b; }}
    tr.detail-row td {{ background: #faf8f5; padding: 14px 16px; }}
    .detail-box {{ display: flex; flex-direction: column; gap: 12px; }}
    .detail-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; font-size: 13px; }}
    .topics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 10px; }}
    .topic-card {{ border-radius: 10px; padding: 11px 13px; border: 1.5px solid #e4e4e7; border-left-width: 5px; }}
    .topic-implemented {{ background: #f0fdf4; border-color: #86efac; border-left-color: #16a34a; color: #14532d; }}
    .topic-monitoring {{ background: #eff6ff; border-color: #93c5fd; border-left-color: #2563eb; color: #1e3a8a; }}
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
      <span class="pill-mon">Monitorando (0 codigo / informativo)</span>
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
    drift_pass, drift_total = _drift_check_counts(report["drift"])
    drift_lbl = f"{report['drift'].get('status', 'N/A')} ({drift_pass}/{drift_total})" if drift_total > 0 else str(report["drift"].get("status", "N/A"))
    lines = [
        f"# Radar Check CEH — {report['timestamp_utc']} (Read-Only)",
        "",
        f"- **Drift Check:** `{drift_lbl}`",
        f"- **Orcamento always_on:** `{report['drift'].get('checks', {}).get('always_on_budget', {}).get('total_bytes', 0)} / {report['drift'].get('checks', {}).get('always_on_budget', {}).get('limit_bytes', 22000)} B`",
        f"- **Changelog comprimido:** `{report['changelog']['raw_bytes']} B -> {report['changelog']['filtered_bytes']} B ({report['changelog']['compression_pct']}%)`",
        f"- **Telemetria ({report['telemetry']['days']}d):** `{report['telemetry']['total']} eventos · p95 {report['telemetry']['p95_latency_ms']} ms · {report['telemetry']['deny']} deny`",
    ]
    cli_vers = report.get("cli_versions") or {}
    if cli_vers.get("local") or cli_vers.get("web"):
        lines.append(
            f"- **CLI (local vs web):** `local={cli_vers.get('local') or 'N/A'} · web={cli_vers.get('web') or 'N/A'}`"
        )
    if report.get("native_feeds"):
        feed_sum = ", ".join(f"{k}={v.get('status')}" for k, v in report["native_feeds"].items())
        lines.append(f"- **Feeds nativos:** `{feed_sum}`")
    ext = report.get("external_feed") or {}
    if isinstance(ext, dict) and ext.get("enabled"):
        lines.append(f"- **External feed:** `{ext.get('status')}` (`{ext.get('path')}`)")
    if html_path:
        lines.append(f"- **Relatorio Visual HTML:** `{html_path}`")
    triage_pending = report.get("triage_pending")
    if isinstance(triage_pending, list):
        if triage_pending:
            lines.append(f"- **Triagem pendente ({len(triage_pending)}):** `{', '.join(triage_pending[:5])}`")
        else:
            lines.append("- **Triagem pendente:** `0`")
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
    skip_feeds: bool = False,
    external_feed_path: Path | None = None,
    check_triage: bool = False,
    reports_dir: Path | None = None,
) -> dict[str, Any]:
    now = utc_now()
    now_local = local_now()
    enhancements_dir = projects_dir / "antigravity-harness-enhancements"
    baseline_path = repo_root / ".ceh" / "radar-baseline.json"
    baseline = load_baseline(baseline_path)
    prev_markers = (
        baseline.get("external_markers") if isinstance(baseline.get("external_markers"), dict) else {}
    )

    changelog_data: dict[str, Any] = {
        "raw_bytes": 0,
        "filtered_bytes": 0,
        "compression_pct": 0.0,
        "surfaces": {},
    }
    cli_versions: dict[str, str] = {"local": "", "web": ""}
    llms_urls: list[str] = []
    research_urls = extract_research_urls(repo_root / "RESEARCH-SOURCES.md")
    link_checks: list[dict[str, Any]] = []
    native_feeds: dict[str, Any] = {}

    if not offline:
        st_cl, _, cl_text = fetch_text(CHANGELOG_URL, timeout=25.0)
        if st_cl != 200 or len(cl_text) < 200_000:
            st_retry, _, cl_retry = fetch_text(CHANGELOG_URL, timeout=25.0)
            if st_retry == 200 and len(cl_retry) > len(cl_text):
                st_cl, cl_text = st_retry, cl_retry
        if st_cl == 200 and cl_text:
            changelog_data = parse_changelog(cl_text, max_releases_per_surface=max_releases)

        web_cli_rels = changelog_data.get("surfaces", {}).get("Antigravity CLI", [])
        web_cli_top = web_cli_rels[0]["version"] if web_cli_rels else ""
        cli_versions["web"] = web_cli_top

        local_cli_raw = fetch_local_agy_changelog()
        local_cli_rels = parse_local_agy_changelog(local_cli_raw, max_releases=max_releases)
        if local_cli_rels:
            cli_versions["local"] = local_cli_rels[0]["version"]
            if _version_tuple(local_cli_rels[0]["version"]) > _version_tuple(web_cli_top or "0.0.0"):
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

        for u in research_urls:
            link_checks.append(check_url_status(u, timeout=6.0))

        if not skip_feeds:
            native_feeds = collect_native_feeds(prev_markers=prev_markers)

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
        "removed": sorted(prev_llms - curr_llms) if (prev_llms and curr_llms) else [],
    }

    drift = run_drift_check(repo_root)
    telemetry = aggregate_telemetry(enhancements_dir, days=days)
    experience_triggers = parse_experience_triggers(enhancements_dir)
    validated_ui_app = parse_validated_ui_app(repo_root) or str(baseline.get("validated_ui_app") or "")
    external_feed = load_external_feed(external_feed_path, prev_markers=prev_markers)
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
        research_urls=research_urls,
        cli_versions=cli_versions,
        validated_ui_app=validated_ui_app,
        native_feeds=native_feeds,
        external_feed=external_feed,
        prev_external_markers=prev_markers,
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

    triage_pending = (
        find_triage_pending(reports_dir or (repo_root / "reports" / "radar"))
        if check_triage
        else None
    )

    return {
        "timestamp_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timestamp_ptbr": format_ptbr_datetime(now_local),
        "date_slug": now_local.strftime("%Y-%m-%d"),
        "date_label": now.strftime("%Y-%m-%d_%H%M%S"),
        "offline": offline,
        "changelog": changelog_data,
        "cli_versions": cli_versions,
        "validated_ui_app": validated_ui_app,
        "surface_deltas": surface_deltas,
        "llms": {"urls": llms_urls, "diff": llms_diff},
        "link_checks": link_checks,
        "native_feeds": native_feeds,
        "external_feed": external_feed,
        "drift": drift,
        "telemetry": telemetry,
        "experience_triggers": experience_triggers,
        "decision2_pregate": decision2_pregate,
        "triage_pending": triage_pending,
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
    parser.add_argument("--skip-feeds", action="store_true", help="Pula feeds gratuitos RSS/JSON/Atom")
    parser.add_argument("--external-feed", default=None, help="Caminho para envelope JSON externo (ex.: Firecrawl)")
    parser.add_argument("--check-triage", action="store_true", help="Lista relatorios sem triagem em decisions.json")
    parser.add_argument("--strict-triage", action="store_true", help="Retorna exit 2 se houver relatorios sem triagem")
    parser.add_argument("--with-decision2", action="store_true", help="Ativa pre-gate read-only Gemini Decision 2 (opt-in)")
    parser.add_argument("--no-html", action="store_true", help="Nao gera arquivo HTML em reports/radar/")
    parser.add_argument("--json", action="store_true", help="Imprime o relatorio completo em JSON")
    parser.add_argument("--save-baseline", action="store_true", help="Salva .ceh/radar-baseline.json")
    parser.add_argument("--timestamped", action="store_true", help="Usa sufixo _HHMMSS no nome do arquivo HTML")
    args = parser.parse_args(argv)

    reports_dir = Path(args.reports_dir).resolve()
    check_triage = bool(args.check_triage or args.strict_triage)
    ext_path = Path(args.external_feed).resolve() if args.external_feed else None

    report = collect_radar_report(
        repo_root=repo_root,
        projects_dir=Path(args.projects_dir).resolve(),
        offline=args.offline,
        max_releases=max(1, args.releases),
        days=max(1, args.days),
        with_decision2=args.with_decision2,
        skip_feeds=args.skip_feeds,
        external_feed_path=ext_path,
        check_triage=check_triage,
        reports_dir=reports_dir,
    )

    html_path: Path | None = None
    if not args.no_html:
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
        if check_triage:
            report["triage_pending"] = find_triage_pending(reports_dir)

    if args.save_baseline:
        save_baseline(repo_root / ".ceh" / "radar-baseline.json", report)

    if args.json:
        out = dict(report)
        if html_path:
            out["html_report_path"] = str(html_path)
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(render_markdown_summary(report, html_path))

    if args.strict_triage and (report.get("triage_pending") or []):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
