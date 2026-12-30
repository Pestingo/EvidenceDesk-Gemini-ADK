"""Small deterministic evidence auditor. It is not an LLM or a web search engine."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "data" / "knowledge.json"
MAX_CLAIMS = 20
MAX_VALUE = 160
FIELD = re.compile(r"^[a-z][a-z0-9_]{0,47}$")

def normalize(value: str) -> str:
    return " ".join(value.casefold().split())

def load_sources():
    return json.loads(CORPUS.read_text(encoding="utf-8"))["sources"]

def parse_claims(text: str):
    """One field=value assertion per line; unknown fields are valid."""
    claims = []
    for line in text.splitlines():
        if not line.strip():
            continue
        field, sep, value = line.partition("=")
        field, value = field.strip().lower(), value.strip()
        if not sep or not FIELD.fullmatch(field) or not value or len(value) > MAX_VALUE:
            raise ValueError("Use field=value (one per line; value up to 160 characters).")
        claims.append({"field": field, "claimed": value})
        if len(claims) > MAX_CLAIMS:
            raise ValueError("Submit at most 20 claims per audit.")
    if not claims:
        raise ValueError("Enter at least one field=value claim.")
    return claims

def retrieve(claims, sources):
    """Exact field search; only observed source facts can enter the ledger."""
    return [
        {**c, "evidence": [
            {"source_id": s["id"], "title": s["title"], "value": s["facts"][c["field"]]}
            for s in sources if c["field"] in s["facts"]
        ]}
        for c in claims
    ]

def critique(ledger):
    findings = []
    for row in ledger:
        values = {normalize(e["value"]): e["value"] for e in row["evidence"]}
        canonical = None
        if not values:
            status = "unknown"
        elif len(values) > 1:
            status = "conflicting"
        else:
            canonical = next(iter(values.values()))
            status = "supported" if normalize(row["claimed"]) in values else "contradicted"
        findings.append({**row, "status": status, "canonical": canonical})
    return findings

def revise(findings):
    """Do not supply unsupported facts, resolve conflicting evidence, or invent sources."""
    lines = ["## Revised statement", "", "Fictional source corpus only."]
    for f in findings:
        field = f["field"].replace("_", " ").capitalize()
        ids = ", ".join(dict.fromkeys(e["source_id"] for e in f["evidence"]))
        if f["status"] in ("supported", "contradicted"):
            lines.append(f"- {field}: {f['canonical']} [{ids}]")
        elif f["status"] == "conflicting":
            lines.append(f"- {field}: conflicting records; verify before stating a value. [{ids}]")
        else:
            lines.append(f"- {field}: not established in the supplied records.")
    return "\n".join(lines)

def audit(text, sources=None):
    claims = parse_claims(text)
    ledger = retrieve(claims, load_sources() if sources is None else sources)
    findings = critique(ledger)
    return {"mode": "offline_fixture", "claims": claims,
            "trace": [
                {"step": "evidence_search", "claims": len(claims), "source_matches": sum(len(r["evidence"]) for r in ledger)},
                {"step": "critic", "statuses": {s: sum(f["status"] == s for f in findings) for s in ("supported","contradicted","unknown","conflicting")}},
                {"step": "reviser", "claims": len(findings)}],
            "findings": findings, "revised": revise(findings)}

DEMO = """weekday_open=08:00
weekday_close=20:00
visitor_fee=R0
wifi=unlimited
holiday_open=09:00
childcare=available"""
