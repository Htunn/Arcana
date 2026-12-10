#!/usr/bin/env python3
"""Validate Arcana agents, skills, templates, and workflow consistency."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def front_matter(path: Path) -> dict:
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    if not m:
        err(f"{path.relative_to(ROOT)}: missing YAML front-matter")
        return {}
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        err(f"{path.relative_to(ROOT)}: invalid YAML front-matter ({e})")
        return {}
    return data if isinstance(data, dict) else {}


def need(path: Path, fm: dict, keys: list[str]) -> None:
    for k in keys:
        if not fm.get(k):
            err(f"{path.relative_to(ROOT)}: front-matter missing '{k}'")


agents = {p.stem: p for p in sorted((ROOT / "agents").glob("*.md"))}
skills = {p.parent.name: p for p in sorted((ROOT / "copilot/skills").glob("*/SKILL.md"))}

for name, p in agents.items():
    fm = front_matter(p)
    need(p, fm, ["name", "description", "model", "tools"])
    if fm.get("name") != name:
        err(f"{p.relative_to(ROOT)}: name '{fm.get('name')}' does not match file name")
for name, p in skills.items():
    fm = front_matter(p)
    need(p, fm, ["name", "description", "license", "metadata"])
    if fm.get("name") != name:
        err(f"{p.relative_to(ROOT)}: name '{fm.get('name')}' does not match directory name")

for name in sorted(set(agents) ^ set(skills)):
    err(f"'{name}' exists as {'agent' if name in agents else 'skill'} only; agents and skills must be paired")

for p in [*agents.values(), *skills.values()]:
    if "## Git Commit Policy" not in p.read_text(encoding="utf-8"):
        err(f"{p.relative_to(ROOT)}: missing '## Git Commit Policy' section")

# Every top-level section of the spec template must appear in the roles that embed it.
template = (ROOT / "templates/SPEC-template.md").read_text(encoding="utf-8")
sections = re.findall(r"^## (.+)$", template, re.M)
for role in ("software-architect", "product-manager"):
    for p in (agents.get(role), skills.get(role)):
        if p is None:
            continue
        text = p.read_text(encoding="utf-8")
        for s in sections:
            if f"## {s}" not in text:
                err(f"{p.relative_to(ROOT)}: spec template section '## {s}' missing")
        # Metadata fields and the Decision Records header must match the template.
        for line in template.splitlines():
            if line.startswith("- **") and line.split("**")[1] in ("Epic", "Budget", "Design Review", "Approver"):
                if line not in text:
                    err(f"{p.relative_to(ROOT)}: spec metadata line '{line}' differs from the template")
        if "| ID | Title | Status | Owner role | Expiry (SDR) / session date (DR) |" not in text:
            err(f"{p.relative_to(ROOT)}: Decision Records table header differs from the spec template")

# The ADR, SDR, and Design Review templates must appear in the roles that own them, and the orchestrator must use them.
def template_sections(path: str) -> list[str]:
    return re.findall(r"^## (.+)$", (ROOT / path).read_text(encoding="utf-8"), re.M)


# The repository is organisation-neutral: no terms tied to a specific organisation.
ORG_TERMS = re.compile(r"\bGCC\b|govtech|gov\.sg|\bOrbit\b|\bPCSA\b|\bSingapore\b", re.I)
for md in sorted(ROOT.rglob("*.md")):
    if ".git" in md.relative_to(ROOT).parts:
        continue
    m = ORG_TERMS.search(md.read_text(encoding="utf-8"))
    if m:
        err(f"{md.relative_to(ROOT)}: organisation-specific term '{m.group(0)}'")


ADR_STATUS = r"(Proposed|Accepted|Deprecated|Superseded by ADR-\d{3})"
SDR_STATUS = r"(Proposed|Accepted|Deprecated|Superseded by SDR-\d{3})"
DR_STATUS = r"(Registered|DesignReviewed|DesignReviewExempted)"
records = {
    "ADR": ("templates/ADR-template.md", "software-architect", "docs/adr", ADR_STATUS, ["Status", "Date", "Deciders", "Related"]),
    "SDR": (
        "templates/SDR-template.md",
        "devsecops-architect",
        "docs/sdr",
        SDR_STATUS,
        ["Status", "Date", "Type", "Finding source", "Raised by", "Security Champion", "Risk owner", "Approver", "Remediation ticket", "Related", "Expiry"],
    ),
    "DR": (
        "templates/DESIGN-REVIEW-template.md",
        "software-architect",
        "docs/design-review",
        DR_STATUS,
        ["Status", "Sprint", "Duration", "Presenter", "Reviewers", "Type", "Session date", "Subject", "Related"],
    ),
}
for kind, (tpl, owner, folder, status_re, fields) in records.items():
    tpl_path = ROOT / tpl
    if not tpl_path.exists():
        err(f"{tpl}: missing")
        continue
    # Generated records must not name the tooling that produced them.
    if re.search(r"arcana", tpl_path.read_text(encoding="utf-8"), re.I):
        err(f"{tpl}: must not mention the tool name")
    sections_k = template_sections(tpl)
    for p in (agents.get(owner), skills.get(owner)):
        if p is None:
            continue
        text = p.read_text(encoding="utf-8")
        for s in sections_k:
            if f"## {s}" not in text:
                err(f"{p.relative_to(ROOT)}: {kind} template section '## {s}' missing")
        if f"{kind}-NNN" not in text:
            err(f"{p.relative_to(ROOT)}: {kind} template missing")
        if tpl_path.read_text(encoding="utf-8").strip() not in text:
            err(f"{p.relative_to(ROOT)}: embedded {kind} template differs from {tpl}")
    mention = "Design Review" if kind == "DR" else kind
    for role in ("spec-driver",):
        for p in (agents.get(role), skills.get(role)):
            if p is not None and mention not in p.read_text(encoding="utf-8"):
                err(f"{p.relative_to(ROOT)}: does not mention {mention}")

    seen: set[str] = set()
    for rec in sorted((ROOT / folder).glob(f"{kind}-*.md")):
        rel = rec.relative_to(ROOT)
        m = re.match(rf"{kind}-(\d{{3}})-[a-z0-9]+(-[a-z0-9]+)*\.md$", rec.name)
        if not m:
            err(f"{rel}: file name must be {kind}-NNN-kebab-slug.md")
            continue
        num = m.group(1)
        if num in seen:
            err(f"{rel}: duplicate {kind} number {num}")
        seen.add(num)
        text = rec.read_text(encoding="utf-8")
        if not re.search(rf"^# {kind}-{num}: .+", text, re.M):
            err(f"{rel}: title must be '# {kind}-{num}: …'")
        for s in sections_k:
            if f"## {s}" not in text:
                err(f"{rel}: section '## {s}' missing")
        for f in fields:
            if not re.search(rf"^- \*\*{f}\*\*: .+", text, re.M):
                err(f"{rel}: metadata field '{f}' missing")
        sm = re.search(r"^- \*\*Status\*\*: (.+)$", text, re.M)
        if sm and not re.fullmatch(status_re, sm.group(1).strip()):
            err(f"{rel}: invalid status '{sm.group(1).strip()}'")
        if kind == "SDR":
            tm = re.search(r"^- \*\*Type\*\*: (.+)$", text, re.M)
            ex = re.search(r"^- \*\*Expiry\*\*: (.+)$", text, re.M)
            if tm and tm.group(1).strip() not in ("Deviation", "Risk Acceptance"):
                err(f"{rel}: invalid type '{tm.group(1).strip()}'")
            if tm and tm.group(1).strip() == "Risk Acceptance" and ex and not re.match(r"\d{4}-\d{2}-\d{2}", ex.group(1).strip()):
                err(f"{rel}: Risk Acceptance needs an 'Expiry' date")
        if kind == "DR":
            tm = re.search(r"^- \*\*Type\*\*: (.+)$", text, re.M)
            if tm and tm.group(1).strip() not in ("For Info", "Discussion", "Decision"):
                err(f"{rel}: invalid type '{tm.group(1).strip()}'")
            if sm and sm.group(1).strip() == "DesignReviewExempted":
                ex = re.search(r"^- \*\*Exempted by\*\*: (.+)$", text, re.M)
                if not ex or ex.group(1).strip().startswith("["):
                    err(f"{rel}: DesignReviewExempted needs a named 'Exempted by' approver")

# The orchestrator must define the same phases in the agent, the skill, and the README.
def phases(text: str) -> set[str]:
    return set(re.findall(r"^#{2,3} Phase (\d+)", text, re.M))

sd_agent = phases((ROOT / "agents/spec-driver.md").read_text(encoding="utf-8"))
sd_skill = phases((ROOT / "copilot/skills/spec-driver/SKILL.md").read_text(encoding="utf-8"))
if sd_agent != sd_skill:
    err(f"spec-driver phases differ: agent {sorted(sd_agent)} vs skill {sorted(sd_skill)}")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
readme_phases = set(re.findall(r"^Phase (\d+)\s", readme, re.M))
if readme_phases != sd_agent:
    err(f"README phase list {sorted(readme_phases)} differs from spec-driver {sorted(sd_agent)}")

# Roles referenced in the README must be real and complete.
m = re.search(r"for all (\d+) roles", readme)
if m and int(m.group(1)) != len(skills):
    err(f"README says {m.group(1)} roles but {len(skills)} skills exist")
for name in agents:
    if f"`{name}`" not in readme:
        err(f"README roles table does not mention '{name}'")

# Declared Defaults: the template section and the orchestrator rules that enforce it (ADR-006).
if "## Declared Defaults" not in template:
    err("templates/SPEC-template.md: '## Declared Defaults' section missing")
for p in (agents.get("spec-driver"), skills.get("spec-driver")):
    if p is not None:
        text = p.read_text(encoding="utf-8")
        for needle in ("Declared Defaults", "DF-", "Unconfirmed"):
            if needle not in text:
                err(f"{p.relative_to(ROOT)}: does not mention '{needle}'")
ENGINEERS = ("backend-engineer", "frontend-engineer", "mobile-app-engineer", "data-engineer", "ml-engineer", "ai-engineer", "platform-engineer")
for role in (*ENGINEERS, "code-reviewer", "qa-engineer"):
    for p in (agents.get(role), skills.get(role)):
        if p is not None and "DF-" not in p.read_text(encoding="utf-8"):
            err(f"{p.relative_to(ROOT)}: does not mention declared defaults (DF-)")

# Handoff checkpoint: the template, the orchestrator that embeds it, and the roles that resume from it (ADR-007).
handoff_tpl = ROOT / "templates/HANDOFF-template.md"
if not handoff_tpl.exists():
    err("templates/HANDOFF-template.md: missing")
else:
    handoff = handoff_tpl.read_text(encoding="utf-8")
    handoff_phases = set(re.findall(r"^\| (\d+) \|", handoff, re.M))
    if handoff_phases != sd_agent:
        err(f"templates/HANDOFF-template.md: phase rows {sorted(handoff_phases)} differ from spec-driver {sorted(sd_agent)}")
    for p in (agents.get("spec-driver"), skills.get("spec-driver")):
        if p is not None and handoff.strip() not in p.read_text(encoding="utf-8"):
            err(f"{p.relative_to(ROOT)}: embedded handoff template differs from templates/HANDOFF-template.md")
for role in (*ENGINEERS, "qa-engineer"):
    for p in (agents.get(role), skills.get(role)):
        if p is not None and "-handoff.md" not in p.read_text(encoding="utf-8"):
            err(f"{p.relative_to(ROOT)}: does not mention the handoff file (SPEC-NNN-handoff.md)")

if errors:
    print("\n".join(f"ERROR: {e}" for e in errors))
    sys.exit(1)
n_adr = len(list((ROOT / "docs/adr").glob("ADR-*.md")))
n_sdr = len(list((ROOT / "docs/sdr").glob("SDR-*.md")))
n_dr = len(list((ROOT / "docs/design-review").glob("DR-*.md")))
print(f"ok: {len(agents)} agents, {len(skills)} skills, {len(sd_agent)} workflow phases, {n_adr} ADRs, {n_sdr} SDRs, {n_dr} design reviews")
