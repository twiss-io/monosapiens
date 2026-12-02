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
            "id": str(meta.get("pillar", folder.name[:2])),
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
    }


# ---------- page ----------

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mono Sapiens</title>
<style>
:root{--bg:#0f1011;--card:#16181a;--card2:#1b1e20;--line:#2b2f31;--ink:#eceeea;--muted:#9a9f9c;--dim:#666b69;--accent:#e8ebe6;--warm:#e0b46a;--good:#8fc79a;--mono:ui-monospace,SFMono-Regular,Menlo,monospace;--sans:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans)}
body{padding:22px clamp(14px,3vw,34px) 34px}
.wrap{max-width:1180px;margin:0 auto}
header{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:16px}
.k{font:10px var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
h1{margin:6px 0 0;font-size:clamp(26px,4vw,40px);letter-spacing:-.045em;font-weight:560}
.meta{display:flex;gap:18px;flex-wrap:wrap}
.meta div{font:11px var(--mono);color:var(--muted)}.meta b{display:block;color:var(--ink);font-weight:500;font-size:13px;margin-top:3px}
.banner{margin-top:16px;border:1px solid #4a4030;background:#1d1a14;color:#ead7b0;padding:12px 14px;border-radius:6px;font-size:13px;line-height:1.5}
.grid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:16px;margin-top:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px;min-width:0}
.card h2{margin:0 0 12px;font-size:13px;font-weight:540;display:flex;justify-content:space-between;align-items:center}
.card h2 span{font:10px var(--mono);color:var(--dim);font-weight:400}
.wheelbox{display:grid;grid-template-columns:minmax(0,1fr) 250px;gap:14px;align-items:center}
svg.wheel{width:100%;height:auto;max-height:440px;display:block}
.wedge{cursor:pointer;transition:opacity .2s}
.wedge:hover{opacity:.85}
.detail .t{font-size:18px;font-weight:540;letter-spacing:-.02em;margin:4px 0 6px}
.detail p{color:var(--muted);font-size:12.5px;line-height:1.55;margin:0 0 12px}
.stat{display:flex;justify-content:space-between;border-top:1px solid var(--line);padding:8px 0;font:11.5px var(--mono);color:var(--muted)}
.stat b{color:var(--ink);font-weight:500}
.bar{height:5px;background:var(--card2);border-radius:3px;overflow:hidden;margin-top:6px}.bar i{display:block;height:100%;background:var(--accent);width:0;transition:width .9s cubic-bezier(.2,.8,.2,1)}
.list{display:flex;flex-direction:column;gap:6px}
.row{display:flex;justify-content:space-between;gap:12px;align-items:center;padding:9px 10px;background:var(--card2);border-radius:6px;font-size:12.5px}
.row small{font:10.5px var(--mono);color:var(--muted);white-space:nowrap}
.empty{color:var(--dim);font-size:12px;line-height:1.5;padding:10px;border:1px dashed var(--line);border-radius:6px}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:16px}
.budget{display:flex;height:26px;border-radius:5px;overflow:hidden;margin:6px 0 10px}
.budget i{display:block;height:100%;transition:flex-grow 1s}
.legend{display:grid;grid-template-columns:1fr 1fr;gap:4px 12px}
.legend div{display:flex;align-items:center;gap:7px;font:10.5px var(--mono);color:var(--muted)}
.legend span{width:8px;height:8px;border-radius:2px;display:inline-block}
.heat{display:grid;grid-template-columns:repeat(12,1fr);gap:3px}
.heat .col{display:grid;grid-template-rows:repeat(7,1fr);gap:3px}
.heat i{aspect-ratio:1;border-radius:2px;background:var(--card2)}
.pills{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:16px}
.pill{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:11px;cursor:pointer;transition:border-color .2s}
.pill:hover,.pill.on{border-color:#7d837f}
.pill .n{font:10px var(--mono);color:var(--dim)}.pill .t{font-size:12.5px;font-weight:520;margin:3px 0 7px}
.pill .g{font:10px var(--mono);color:var(--muted)}
.ms{display:flex;gap:9px;align-items:flex-start;font-size:12.5px;padding:7px 0;border-top:1px solid var(--line)}
.ms .b{width:13px;height:13px;border:1px solid var(--muted);border-radius:3px;flex:none;margin-top:2px}
.ms.done .b{background:var(--good);border-color:var(--good)}.ms.done span{color:var(--dim);text-decoration:line-through}
footer{margin-top:18px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font:10.5px var(--mono);color:var(--dim)}
@media(max-width:900px){.grid{grid-template-columns:1fr}.three{grid-template-columns:1fr}.pills{grid-template-columns:repeat(3,1fr)}}
@media(max-width:620px){.wheelbox{grid-template-columns:1fr}.pills{grid-template-columns:repeat(2,1fr)}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div><div class="k">Mono Sapiens · life OS</div><h1 id="hello">Your clone</h1></div>
  <div class="meta">
    <div>Season<b id="m-season">—</b></div>
    <div>Onboarding<b id="m-onb">—</b></div>
    <div>Journal streak<b id="m-streak">—</b></div>
    <div>Vault<b id="m-ver">—</b></div>
  </div>
</header>
<div id="banner"></div>

<div class="grid">
  <section class="card">
    <h2>The 12-pillar flywheel <span>wedge = your score · ring = onboarding</span></h2>
    <div class="wheelbox">
      <svg class="wheel" id="wheel" viewBox="-220 -220 440 440" role="img" aria-label="Twelve pillar wheel"></svg>
      <div class="detail" id="detail"></div>
    </div>
  </section>
  <section class="card">
    <h2>Today <span id="today"></span></h2>
    <div class="k" style="margin-bottom:7px">People to reach</div>
    <div class="list" id="due"></div>
    <div class="k" style="margin:14px 0 7px">Birthdays in the next 30 days</div>
    <div class="list" id="bdays"></div>
    <div class="k" style="margin:14px 0 7px">Open deals</div>
    <div class="list" id="deals"></div>
  </section>
</div>

<div class="pills" id="pills"></div>

<div class="three">
  <section class="card"><h2>168-hour week <span id="b-total"></span></h2><div class="budget" id="budget"></div><div class="legend" id="legend"></div></section>
  <section class="card"><h2>Milestones <span id="ms-count"></span></h2><div id="milestones"></div></section>
  <section class="card"><h2>Journal · 12 weeks <span id="j-count"></span></h2><div class="heat" id="heat"></div>
    <div class="k" style="margin:16px 0 7px">Recently changed</div><div class="list" id="recent"></div></section>
</div>

<footer><span id="built"></span><span>Private. Built from files on this computer. Nothing here is sent anywhere.</span></footer>
</div>

<script>
const D = __DATA__;
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const palette = ['#d9dcd7','#bfc4c0','#a6aca8','#8e9590','#e0b46a','#c99f5e','#b08a52','#8fc79a','#7bb087','#699a75','#9db4d6','#8399bb'];

$('hello').textContent = D.alias ? D.alias + "'s clone" : 'Your clone';
$('m-season').textContent = D.season || 'not set';
const answered = D.pillars.reduce((a,p)=>a+p.answered,0), total = D.pillars.reduce((a,p)=>a+p.total,0);
$('m-onb').textContent = `${answered}/${total} answers`;
$('m-streak').textContent = D.streak + (D.streak === 1 ? ' day' : ' days');
$('m-ver').textContent = 'v' + D.vault_version;
$('today').textContent = new Date(D.today).toLocaleDateString(undefined,{weekday:'short',day:'numeric',month:'short'});
$('built').textContent = 'Built ' + D.built + (D.inbox ? ` · ${D.inbox} item(s) in inbox to sort` : '');
if (D.setup !== 'done') {
  $('banner').innerHTML = `<div class="banner"><b>Setup not finished.</b> Say <i>"set me up"</i> to your Mono Sapiens: vault, Telegram, Google Calendar and check-ins, about 15 minutes.</div>`;
} else if (D.onboarding !== 'done') {
  $('banner').innerHTML = `<div class="banner"><b>Onboarding ${D.onboarding === 'in-progress' ? 'in progress' : 'not started'}.</b> Say <i>"let's do onboarding"</i> to your Mono Sapiens. Start with any pillar; each answer fills the ring around the wheel.</div>`;
}

// ---- wheel ----
const svg = $('wheel'), NS = 'http://www.w3.org/2000/svg', N = D.pillars.length || 12;
const R0 = 46, R1 = 168, RING = 180;
function arc(r0, r1, a0, a1){
  const p = (r,a)=>[r*Math.cos(a), r*Math.sin(a)];
  const [x0,y0]=p(r1,a0),[x1,y1]=p(r1,a1),[x2,y2]=p(r0,a1),[x3,y3]=p(r0,a0), big = a1-a0>Math.PI?1:0;
  return `M${x0} ${y0}A${r1} ${r1} 0 ${big} 1 ${x1} ${y1}L${x2} ${y2}A${r0} ${r0} 0 ${big} 0 ${x3} ${y3}Z`;
}
function el(tag, attrs){ const e=document.createElementNS(NS,tag); for(const k in attrs) e.setAttribute(k,attrs[k]); return e; }
for (let i=1;i<=5;i++) svg.appendChild(el('circle',{r:R0+(R1-R0)*i/5,fill:'none',stroke:'#24282a','stroke-width':1}));
const wedges = [];
D.pillars.forEach((p,i)=>{
  const gap=.012, a0=-Math.PI/2+i*2*Math.PI/N+gap, a1=-Math.PI/2+(i+1)*2*Math.PI/N-gap, mid=(a0+a1)/2;
  const g = el('g',{class:'wedge'});
  g.appendChild(el('path',{d:arc(R0,R1,a0,a1),fill:'#191c1e'}));
  const fill = el('path',{fill:palette[i%12],opacity:p.score==null?.28:.9});
  g.appendChild(fill);
  g.appendChild(el('path',{d:arc(RING,RING+7,a0,a1),fill:'#262a2c'}));
  const ring = el('path',{fill:'#eceeea'});
  g.appendChild(ring);
  const lx=(R1+34)*Math.cos(mid), ly=(R1+34)*Math.sin(mid);
  const t = el('text',{x:lx,y:ly+3,'text-anchor':'middle',fill:'#9a9f9c','font-size':10,'font-family':'ui-monospace,Menlo,monospace'});
  t.textContent = p.id; g.appendChild(t);
  g.addEventListener('click',()=>select(i));
  svg.appendChild(g);
  const target = p.score!=null ? Math.max(.05,Math.min(1,p.score/10)) : Math.max(.08,p.filled/Math.max(1,p.notes)*.6);
  wedges.push({fill,ring,a0,a1,target,onb:Math.min(1,p.answered/p.total)});
});
const hub = el('circle',{r:R0-6,fill:'#121415',stroke:'#2b2f31'}); svg.appendChild(hub);
const ht = el('text',{y:-2,'text-anchor':'middle',fill:'#eceeea','font-size':17,'font-weight':560}); ht.textContent=Math.round(answered/Math.max(1,total)*100)+'%'; svg.appendChild(ht);
const hs = el('text',{y:13,'text-anchor':'middle',fill:'#666b69','font-size':8,'font-family':'ui-monospace,Menlo,monospace'}); hs.textContent='ONBOARDED'; svg.appendChild(hs);
let start=null;
function tick(ts){ start??=ts; const k=Math.min(1,(ts-start)/1100), e=1-Math.pow(1-k,3);
  wedges.forEach((w,i)=>{ const kk=Math.max(0,Math.min(1,e*1.25-i*.02));
    w.fill.setAttribute('d',arc(R0,R0+(R1-R0)*w.target*kk,w.a0,w.a1));
    const a1=w.a0+(w.a1-w.a0)*Math.max(.0001,w.onb*kk); w.ring.setAttribute('d',arc(RING,RING+7,w.a0,a1)); });
  if(k<1) requestAnimationFrame(tick); }
requestAnimationFrame(tick);

function select(i){
  const p = D.pillars[i]; if(!p) return;
  document.querySelectorAll('.pill').forEach((x,j)=>x.classList.toggle('on',j===i));
  const pct = Math.round(p.answered/p.total*100);
  $('detail').innerHTML = `<div class="k">Pillar ${esc(p.id)} · gives ${esc(p.gives)}</div>
    <div class="t">${esc(p.title)}</div><p>${esc(p.governs)}</p>
    <div class="stat"><span>Your score</span><b>${p.score==null?'not rated':p.score+'/10'}</b></div>
    <div class="stat"><span>Onboarding</span><b>${p.answered}/${p.total}</b></div>
    <div class="bar"><i id="pb"></i></div>
    <div class="stat" style="margin-top:8px"><span>Notes with content</span><b>${p.filled}/${p.notes}</b></div>
    <div class="stat"><span>Last touched</span><b>${esc(p.updated||'—')}</b></div>
    <div class="stat"><span>Folder</span><b>${esc(p.folder)}/</b></div>`;
  requestAnimationFrame(()=>{ const b=$('pb'); if(b) b.style.width=pct+'%'; });
}

// ---- pills ----
$('pills').innerHTML = D.pillars.map((p,i)=>`<div class="pill" data-i="${i}"><div class="n">${esc(p.id)} · ${esc(p.gives)}</div><div class="t">${esc(p.title)}</div><div class="g">${p.answered}/${p.total} answered${p.score!=null?' · '+p.score+'/10':''}</div><div class="bar"><i style="width:${Math.round(p.answered/p.total*100)}%"></i></div></div>`).join('');
document.querySelectorAll('.pill').forEach(x=>x.addEventListener('click',()=>select(+x.dataset.i)));
select(0);

// ---- today ----
const empty = msg => `<div class="empty">${msg}</div>`;
$('due').innerHTML = D.due.length ? D.due.map(p=>`<div class="row"><span>${esc(p.name)} <small>· ${esc(p.circle)}</small></span><small>${p.days_since!=null?p.days_since+' days since':'never logged'}</small></div>`).join('') : empty(D.people_total? 'Nobody due this week.' : 'No people yet. Tell your clone about someone you met and it will start your Rolodex.');
$('bdays').innerHTML = D.birthdays.length ? D.birthdays.map(b=>`<div class="row"><span>${esc(b.name)}</span><small>${b.in_days===0?'today':'in '+b.in_days+' days'}</small></div>`).join('') : empty('None in the next 30 days.');
$('deals').innerHTML = D.deals.length ? D.deals.map(d=>`<div class="row"><span>${esc(d.title)}</span><small>${d.decide_by?'decide by '+esc(d.decide_by):'open'}</small></div>`).join('') : empty('No open deals. Describe an opportunity to your clone to create a deal card.');

// ---- 168 ----
const tot = D.budget.reduce((a,b)=>a+b.hours,0);
$('b-total').textContent = tot ? `${tot}/168 h planned` : '';
$('budget').innerHTML = D.budget.map((b,i)=>`<i title="${esc(b.name)}: ${b.hours}h" style="flex-grow:${b.hours};background:${palette[(i*5)%12]}"></i>`).join('') || '';
$('legend').innerHTML = D.budget.map((b,i)=>`<div><span style="background:${palette[(i*5)%12]}"></span>${esc(b.name)} ${b.actual!=null?`<b style="color:${Math.abs(b.actual-b.hours)>b.hours*0.25?'var(--warm)':'var(--ink)'}">${b.actual}</b>/`:''}${b.hours}h</div>`).join('');
if (D.actual_week) $('b-total').textContent += ` · actual ${D.actual_week}`;
if (tot && tot!==168) $('legend').insertAdjacentHTML('afterend', `<div class="empty" style="margin-top:10px">Planned hours add up to ${tot}, not 168.</div>`);

// ---- milestones ----
const done = D.milestones.filter(m=>m.done).length;
$('ms-count').textContent = D.milestones.length ? `${done}/${D.milestones.length} done` : '';
$('milestones').innerHTML = D.milestones.length ? D.milestones.slice(0,9).map(m=>`<div class="ms ${m.done?'done':''}"><div class="b"></div><span>${esc(m.text)}${m.target?` <small style="color:var(--dim);font-family:var(--mono);font-size:10px">· ${esc(m.target)}</small>`:''}</span></div>`).join('') : empty('No milestones yet. They come from your vision board during the identity round of onboarding.');

// ---- journal heatmap ----
const today = new Date(D.today+'T00:00:00'); const start0 = new Date(today); start0.setDate(start0.getDate()-83-((today.getDay()+6)%7)+6);
let cols=''; let count=0;
for(let w=0;w<12;w++){ let c='<div class="col">';
  for(let d=0;d<7;d++){ const dd=new Date(start0); dd.setDate(start0.getDate()+w*7+d); const key=dd.toISOString().slice(0,10);
    const has = key in D.journal; if(has) count++;
    const e = has ? Math.max(.35, (D.journal[key]||6)/10) : 0;
    c+=`<i title="${key}${has?' · energy '+(D.journal[key]||'—'):''}" style="${has?`background:rgba(143,199,154,${e})`:''}"></i>`; }
  cols+=c+'</div>'; }
$('heat').innerHTML = cols; $('j-count').textContent = count+' entries';

$('recent').innerHTML = D.recent.map(r=>`<div class="row"><span style="font:11px var(--mono);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(r.path)}</span><small>${esc(r.when)}</small></div>`).join('');
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=os.environ.get("MONOSAPIENS_VAULT", "~/monosapiens"))
    vault = Path(ap.parse_args().vault).expanduser()
    data = collect(vault)
    out = vault / "dashboard" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out.write_text(PAGE.replace("__DATA__", payload), encoding="utf-8")
    (vault / "dashboard" / "data.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Dashboard: {out}")
    print(f"Pillars: {len(data['pillars'])} · people: {data['people_total']} · deals: {data['deals_total']} · journal entries (84d): {len(data['journal'])}")


if __name__ == "__main__":
    main()
