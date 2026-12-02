#!/usr/bin/env python3
"""Build the Mono Sapiens dashboard from the vault.

Reads the markdown files in the vault and writes one self-contained page:
    <vault>/dashboard/index.html

No network, no external libraries in the page. Run after any vault change:
    python3 build_dashboard.py [--vault ~/monosapiens]
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
from pathlib import Path

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover - fallback when PyYAML is missing
    yaml = None

CIRCLE_DAYS = {"weekly": 7, "monthly": 31, "quarterly": 92, "yearly": 365}
SKIP_NOTES = {"README.md", "onboarding.md"}


# ---------- parsing ----------

def split_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw, body = text[3:end], text[end + 4:]
    return parse_yaml(raw), body


def parse_yaml(raw: str) -> dict:
    if yaml is not None:
        try:
            data = yaml.safe_load(raw)
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    data: dict = {}
    parent = None
    for line in raw.splitlines():
        line = line.split(" #", 1)[0].rstrip()
        if not line.strip():
            continue
        m = re.match(r"^(\s*)([\w\-]+):\s*(.*)$", line)
        if not m:
            continue
        indent, key, val = m.groups()
        val = val.strip().strip('"').strip("'")
        if indent and parent is not None:
            data.setdefault(parent, {})[key] = coerce(val)
        elif val == "":
            parent, data[key] = key, {}
        else:
            parent, data[key] = None, coerce(val)
    return data


def coerce(val: str):
    if val in ("true", "false"):
        return val == "true"
    try:
        return int(val)
    except ValueError:
        try:
            return float(val)
        except ValueError:
            return val


def read(path: Path) -> tuple[dict, str]:
    try:
        return split_frontmatter(path.read_text(encoding="utf-8"))
    except Exception:
        return {}, ""


def as_date(val) -> dt.date | None:
    if isinstance(val, dt.datetime):
        return val.date()
    if isinstance(val, dt.date):
        return val
    if isinstance(val, str) and val:
        for fmt in ("%Y-%m-%d", "%Y-%m"):
            try:
                return dt.datetime.strptime(val, fmt).date()
            except ValueError:
                pass
    return None


def words(body: str) -> int:
    body = re.sub(r"^#.*$", "", body, flags=re.M)
    return len(re.findall(r"\w+", body))


def num(val, default=0):
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


# ---------- collection ----------

def collect(vault: Path) -> dict:
    today = dt.date.today()
    profile, _ = read(vault / "00-core" / "profile.md")
    season, season_body = read(vault / "00-core" / "current-season.md")
    try:
        vinfo = parse_yaml((vault / "vault.yaml").read_text(encoding="utf-8"))
    except Exception:
        vinfo = {}

    pillars = []
    for folder in sorted(vault.glob("[0-1][0-9]-*")):
        if not folder.is_dir() or folder.name.startswith("00"):
            continue
        meta, body = read(folder / "README.md")
        governs = ""
        m = re.search(r"\*\*Governs:\*\*\s*(.+)", body)
        if m:
            governs = m.group(1).strip()
        notes = [p for p in folder.rglob("*.md")
                 if p.name not in SKIP_NOTES and not p.name.startswith("_")]
        filled = 0
        latest = None
        for n in notes:
            _, nb = read(n)
            if words(nb) > 60:
                filled += 1
        for p in folder.rglob("*.md"):
            t = dt.datetime.fromtimestamp(p.stat().st_mtime)
            latest = t if latest is None or t > latest else latest
        answered = int(num(meta.get("onboarding_answered"), 0))
        total = int(num(meta.get("onboarding_total"), 10)) or 10
        score = meta.get("score")
        pillars.append({
            "id": str(meta.get("pillar", folder.name[:2])).zfill(2),
            "folder": folder.name,
            "title": meta.get("title", folder.name),
            "gives": meta.get("gives", ""),
            "governs": governs,
            "score": num(score, None) if score not in (None, "") else None,
            "answered": answered,
            "total": total,
            "notes": len(notes),
            "filled": filled,
            "updated": latest.strftime("%Y-%m-%d") if latest else "",
        })

    # people
    people, due, birthdays = [], [], []
    for p in sorted((vault / "05-people" / "people").glob("*.md")):
        if p.name.startswith("_"):
            continue
        meta, _ = read(p)
        name = meta.get("name") or p.stem.replace("-", " ").title()
        circle = str(meta.get("circle", "monthly"))
        last = as_date(meta.get("last_met"))
        nxt = as_date(meta.get("next_touch"))
        if nxt is None and last and circle in CIRCLE_DAYS:
            nxt = last + dt.timedelta(days=CIRCLE_DAYS[circle])
        person = {"name": name, "circle": circle,
                  "last_met": last.isoformat() if last else "",
                  "next_touch": nxt.isoformat() if nxt else ""}
        people.append(person)
        if circle != "archive" and (nxt is None or nxt <= today + dt.timedelta(days=7)):
            days = (today - last).days if last else None
            due.append({**person, "days_since": days})
        bday = str(meta.get("birthday") or "")
        mm = re.search(r"(\d{2})-(\d{2})$", bday)
        if mm:
            try:
                b = dt.date(today.year, int(mm.group(1)), int(mm.group(2)))
                if b < today:
                    b = dt.date(today.year + 1, b.month, b.day)
                if (b - today).days <= 30:
                    birthdays.append({"name": name, "date": b.isoformat(), "in_days": (b - today).days})
            except ValueError:
                pass
    due.sort(key=lambda x: x["next_touch"] or "0000")
    birthdays.sort(key=lambda x: x["in_days"])

    circles: dict[str, int] = {}
    for person in people:
        circles[person["circle"]] = circles.get(person["circle"], 0) + 1

    # deals
    deals = []
    for p in sorted((vault / "09-work" / "deals").glob("*.md")):
        if p.name.startswith("_"):
            continue
        meta, _ = read(p)
        deals.append({"title": meta.get("title") or p.stem.replace("-", " ").title(),
                      "status": str(meta.get("status", "open")),
                      "decide_by": str(meta.get("decide_by") or "")})

    # milestones
    milestones = []
    _, mb = read(vault / "02-identity" / "milestones.md")
    for line in mb.splitlines():
        m = re.match(r"^\s*[-*]\s*\[( |x|X)\]\s*(.+)$", line)
        if m:
            text = m.group(2).strip()
            pm = re.search(r"pillar:\s*(\d{1,2})", text)
            tm = re.search(r"target:\s*([\d\-]+)", text)
            clean = re.sub(r"\s*\(.*?\)\s*$", "", text)
            milestones.append({"text": clean, "done": m.group(1).lower() == "x",
                               "pillar": pm.group(1).zfill(2) if pm else "",
                               "target": tm.group(1) if tm else ""})

    # journal (last 84 days)
    journal = {}
    for p in (vault / "journal").rglob("*.md"):
        m = re.match(r"(\d{4}-\d{2}-\d{2})", p.name)
        if not m:
            continue
        d = as_date(m.group(1))
        if d and (today - d).days < 84:
            meta, _ = read(p)
            journal[d.isoformat()] = num(meta.get("energy"), 0)
    streak = 0
    d = today
    while d.isoformat() in journal:
        streak += 1
        d -= dt.timedelta(days=1)

    # 168 budget
    budget_meta, _ = read(vault / "04-time" / "168-budget.md")
    hours = budget_meta.get("hours") or {}
    budget = [{"name": str(k), "hours": num(v)} for k, v in hours.items()] if isinstance(hours, dict) else []
    actual, actual_week = {}, ""
    weeks = sorted((vault / "04-time" / "weeks").glob("*.md"))
    if weeks:
        wmeta, _ = read(weeks[-1])
        if isinstance(wmeta.get("actual"), dict):
            actual = {str(k): num(v) for k, v in wmeta["actual"].items()}
            actual_week = str(wmeta.get("week") or weeks[-1].stem)
    for b in budget:
        b["actual"] = actual.get(b["name"])

    # recent changes
    recent = []
    files = [p for p in vault.rglob("*.md") if ".system" not in p.parts and not p.name.startswith("_")]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    for p in files[:8]:
        recent.append({"path": str(p.relative_to(vault)),
                       "when": dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%d %b %H:%M")})

    inbox = len([p for p in (vault / "inbox").glob("*") if p.is_file()])

    # north star declarations, grouped by pillar heading
    north_star = []
    _, nb = read(vault / "00-core" / "north-star.md")
    section = ""
    for line in nb.splitlines():
        h = re.match(r"^##\s+(.+)$", line)
        if h:
            section = h.group(1).strip()
            continue
        m = re.match(r"^\s*[-*]\s+(.+)$", line)
        if m and section:
            north_star.append({"area": section, "text": m.group(1).strip()})

    # season focus
    focus = []
    _, sb = read(vault / "00-core" / "current-season.md")
    fm = re.search(r"##\s*Focus this season[^\n]*\n(.*?)(?=^#{1,6}\s|\Z)", sb, flags=re.S | re.M)
    if fm:
        for line in fm.group(1).splitlines():
            t = line.strip()
            if not t or t[0] in "#|>" or t.startswith("---"):
                continue
            t = re.sub(r"^(?:[-*+]|\d+[.)])\s*(?:\[[ xX]\]\s*)?", "", t).strip()
            if t:
                focus.append(t)
        focus = focus[:5]

    # latest journal entry
    last_journal = {}
    jfiles = sorted((vault / "journal").rglob("*.md"))
    if jfiles:
        jm, jb = read(jfiles[-1])
        text = re.sub(r"^#.*$", "", jb, flags=re.M).strip()
        last_journal = {"date": jfiles[-1].stem[:10], "energy": jm.get("energy"), "excerpt": text[:280]}

    return {
        "built": dt.datetime.now().strftime("%a %d %b %Y, %H:%M"),
        "today": today.isoformat(),
        "alias": profile.get("alias") or "",
        "onboarding": profile.get("onboarding", "not-started"),
        "season": season.get("season") or profile.get("current_season") or "",
        "vault_version": str(vinfo.get("vault_version", "?")),
        "pillars": pillars,
        "people_total": len(people),
        "circles": circles,
        "due": due[:8],
        "birthdays": birthdays[:6],
        "deals": [d for d in deals if d["status"] == "open"][:8],
        "deals_total": len(deals),
        "milestones": milestones,
        "journal": journal,
        "streak": streak,
        "budget": budget,
        "actual_week": actual_week,
        "setup": (profile.get("setup") or {}).get("status", "not-started") if isinstance(profile.get("setup"), dict) else "not-started",
        "recent": recent,
        "inbox": inbox,
        "north_star": north_star,
        "focus": focus,
        "last_journal": last_journal,
        "dashboard": str(profile.get("dashboard") or "wheel"),
        "demo": False,
    }


# ---------- page ----------

DASHBOARDS = [
    # id, name, one-line pitch
    ("wheel", "Flywheel", "The 12 pillars as one wheel: score, onboarding, today."),
    ("command", "Command Center", "Dense dark control room: every number at a glance."),
    ("today", "Today", "A calm daily front door: agenda, people, one move."),
    ("constellation", "Constellation", "Your life as a star map of linked nodes."),
    ("journey", "Journey", "Season and milestones on a road to your north star."),
    ("vision", "Vision Board", "Your declarations as a mood-board wall."),
    ("scorecard", "Scorecard", "A printable report card of all 12 pillars."),
    ("quest", "Quest", "Your life as an RPG character sheet: stats, XP, quests."),
    ("garden", "Garden", "Each pillar a plant that grows as you tend it."),
    ("broadsheet", "Broadsheet", "Your life as this morning's newspaper."),
]


def templates_dir() -> Path:
    """Templates ship next to this script (skill copy) or in the vault's .system copy."""
    here = Path(__file__).resolve().parent
    for cand in (here.parent / "dashboards", here / "dashboards"):
        if cand.is_dir():
            return cand
    return here.parent / "dashboards"


def render(tpl: Path, data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return tpl.read_text(encoding="utf-8").replace("__DATA__", payload)


def gallery(data: dict, available: list, chosen: str) -> str:
    cards = []
    for did, name, pitch in DASHBOARDS:
        if did not in available:
            continue
        cur = ' <em>current</em>' if did == chosen else ''
        cards.append(
            f'<a class="c{" on" if did == chosen else ""}" href="{did}.html">'
            f'<div class="t"><iframe src="{did}.html" loading="lazy" tabindex="-1" aria-hidden="true"></iframe></div>'
            f'<div class="m"><b>{html.escape(name)}{cur}</b><span>{html.escape(pitch)}</span>'
            f'<code>say: "use the {html.escape(name)} dashboard"</code></div></a>'
        )
    css = """:root{color-scheme:dark}*{box-sizing:border-box}
body{margin:0;background:#0e0f10;color:#ecedea;font:14px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;padding:28px clamp(14px,3vw,36px)}
h1{font-size:28px;letter-spacing:-.03em;margin:0 0 6px}p{color:#9a9e9b;margin:0 0 22px;max-width:680px;line-height:1.5}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.c{display:block;text-decoration:none;color:inherit;border:1px solid #2a2e30;border-radius:12px;overflow:hidden;background:#151718;transition:border-color .2s,transform .2s}
.c:hover{border-color:#7e8480;transform:translateY(-2px)}.c.on{border-color:#e0b46a}
.t{position:relative;aspect-ratio:16/10;overflow:hidden;background:#0b0c0d}
.t iframe{position:absolute;top:0;left:0;width:1280px;height:800px;border:0;transform-origin:0 0;pointer-events:none}
.m{padding:12px 14px;border-top:1px solid #2a2e30}.m b{display:block;margin-bottom:3px}.m em{font-style:normal;font-size:11px;color:#e0b46a;margin-left:6px}
.m span{color:#9a9e9b;font-size:12.5px}code{display:block;margin-top:8px;font:11px ui-monospace,Menlo,monospace;color:#7a7e7b}"""
    js = """const fit=()=>document.querySelectorAll('.t').forEach(t=>{const f=t.querySelector('iframe');f.style.transform='scale('+(t.clientWidth/1280)+')'});
addEventListener('resize',fit);fit();"""
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>Mono Sapiens · choose a dashboard</title><style>" + css + "</style></head><body>"
            "<h1>Choose your dashboard</h1><p>Same data, ten ways to see it. Click one to open it full size. "
            "To make one your default, tell your Mono Sapiens which one you want.</p>"
            "<div class=\"g\">" + "".join(cards) + "</div><script>" + js + "</script></body></html>")

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=os.environ.get("MONOSAPIENS_VAULT", "~/monosapiens"))
    vault = Path(ap.parse_args().vault).expanduser()
    data = collect(vault)
    outdir = vault / "dashboard"
    outdir.mkdir(parents=True, exist_ok=True)
    tdir = templates_dir()
    available = [d for d, _, _ in DASHBOARDS if (tdir / f"{d}.html").exists()]
    chosen = data.get("dashboard") if data.get("dashboard") in available else "wheel"
    for did in available:
        (outdir / f"{did}.html").write_text(render(tdir / f"{did}.html", data), encoding="utf-8")
    if chosen in available:
        (outdir / "index.html").write_text(render(tdir / f"{chosen}.html", data), encoding="utf-8")
    (outdir / "gallery.html").write_text(gallery(data, available, chosen), encoding="utf-8")
    (outdir / "data.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Dashboard: {outdir / 'index.html'} (style: {chosen}; {len(available)} styles, gallery.html)")
    print(f"Pillars: {len(data['pillars'])} · people: {data['people_total']} · deals: {data['deals_total']} · journal entries (84d): {len(data['journal'])}")


if __name__ == "__main__":
    main()
