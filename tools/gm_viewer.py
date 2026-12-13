#!/usr/bin/env python3
"""Wyrd Star campaign viewer: a read-only local web page (player-safe views only in the tester pack).

Run from the project root:

    python tools/gm_viewer.py        # player-safe views: party, snapshots, profiles

Then open http://127.0.0.1:8765/ (the script prints the address).

Read-only by design: it only ever opens files for reading, serves a fixed
list of files (no arbitrary paths), and binds to 127.0.0.1 only.
Python standard library only.
"""
import argparse
import hashlib
import html
import json
import os
import re
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SNAPSHOTS = [
    "CHARACTER_MECHANICS.md",
    "PARTY_RESOURCES.md",
    "EFFECTS_AND_CONDITIONS.md",
    "WORLD_MECHANICS.md",
    "ROLL_LEDGER.md",
]
GM_FILES = ["SEALED_ROLLS.md", "FOES_STATE.md"]


# --------------------------------------------------------------------------- file reading (read-only)
def read_text(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None
    except OSError as e:
        return "*(could not read file: %s)*" % e


def mtime(path):
    try:
        return os.stat(path).st_mtime_ns
    except OSError:
        return 0


class Sources:
    def __init__(self, root, gm_enabled, gm_dir):
        self.root = root
        self.mech = os.path.join(root, "memory", "mechanical_state")
        self.chars = os.path.join(root, "memory", "characters")
        self.gm_enabled = gm_enabled
        self.gm_dir = gm_dir or os.path.join(root, "memory", "gm" + "_only")

    def watched(self):
        paths = [os.path.join(self.mech, "session.json"), os.path.join(self.mech, "event_ledger.jsonl")]
        paths += [os.path.join(self.mech, s) for s in SNAPSHOTS]
        paths += [os.path.join(self.chars, p) for p in self.profile_names()]
        if self.gm_enabled:
            paths += [os.path.join(self.gm_dir, g) for g in GM_FILES]
        return paths

    def version(self):
        h = hashlib.sha1()
        for p in self.watched():
            h.update(("%s:%d;" % (p, mtime(p))).encode())
        return h.hexdigest()[:16]

    def profile_names(self):
        try:
            return sorted(n for n in os.listdir(self.chars) if n.endswith(".md"))
        except OSError:
            return []

    def session(self):
        raw = read_text(os.path.join(self.mech, "session.json"))
        if raw is None:
            return None, "session.json not found"
        try:
            return json.loads(raw), None
        except ValueError as e:
            # The engine writes atomically, but be tolerant of a mid-write read.
            return None, "session.json could not be parsed (%s)" % e

    def events(self, limit=60):
        raw = read_text(os.path.join(self.mech, "event_ledger.jsonl")) or ""
        out = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            # Only public fields. sealed_refs are ids only, never sealed content.
            out.append({
                "seq": ev.get("seq"), "tool": ev.get("tool"), "kind": ev.get("kind"),
                "args": ev.get("args") or {}, "rolls": ev.get("rolls") or [],
                "sealed_refs": ev.get("sealed_refs") or [],
            })
        return out[-limit:]

    def doc(self, group, name):
        if group == "snapshot" and name in SNAPSHOTS:
            return read_text(os.path.join(self.mech, name))
        if group == "profile" and name in self.profile_names():
            return read_text(os.path.join(self.chars, name))
        if group == "gm" and self.gm_enabled and name in GM_FILES:
            return read_text(os.path.join(self.gm_dir, name))
        return None


# --------------------------------------------------------------------------- tiny Markdown renderer
def _inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"<em>\1</em>", s)
    return s


def md_to_html(text):
    if text is None:
        return '<p class="muted">File not found.</p>'
    lines = text.replace("\r\n", "\n").split("\n")
    out, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        st = line.strip()
        if st.startswith("```"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            out.append("<pre>%s</pre>" % html.escape("\n".join(buf)))
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", st)
        if m:
            lvl = min(len(m.group(1)) + 1, 6)
            out.append("<h%d>%s</h%d>" % (lvl, _inline(m.group(2)), lvl))
            i += 1
            continue
        if st.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            is_sep = lambda r: all(re.match(r"^:?-{2,}:?$", c) for c in r if c) and any(r)
            has_head = len(cells) > 1 and is_sep(cells[1])
            body = [r for r in cells if not is_sep(r)]
            t = ["<table>"]
            for k, r in enumerate(body):
                tag = "th" if k == 0 and has_head else "td"
                t.append("<tr>%s</tr>" % "".join("<%s>%s</%s>" % (tag, _inline(c), tag) for c in r))
            t.append("</table>")
            out.append("".join(t))
            continue
        if re.match(r"^\s*([-*+]|\d+\.)\s+", line):
            ordered = bool(re.match(r"^\s*\d+\.", line))
            items = []
            while i < n and re.match(r"^\s*([-*+]|\d+\.)\s+", lines[i]):
                items.append(re.sub(r"^\s*([-*+]|\d+\.)\s+", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % _inline(x) for x in items), tag))
            continue
        if st.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>%s</blockquote>" % _inline(" ".join(buf)))
            continue
        if re.match(r"^(-{3,}|\*{3,})$", st):
            out.append("<hr>")
            i += 1
            continue
        if not st:
            i += 1
            continue
        buf = []
        while i < n and lines[i].strip() and not re.match(r"^(#|\||```|>|\s*([-*+]|\d+\.)\s)", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        if not buf:  # safety: unmatched line shape
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % _inline(" ".join(buf)))
    return "\n".join(out)


# --------------------------------------------------------------------------- state summary for the page
def unmarked(track):
    return sum(1 for x in track if x == "")


def wound_penalty(track):
    u = unmarked(track)
    if u == 0:
        return 3
    return 4 - u if u <= 3 else 0


def summarize(src):
    state, err = src.session()
    data = {"version": src.version(), "error": err, "gm": src.gm_enabled,
            "snapshots": SNAPSHOTS, "profiles": src.profile_names(),
            "gm_files": GM_FILES if src.gm_enabled else []}
    if not state:
        return data
    combs = state.get("combatants") or {}
    people = []
    for cid, c in combs.items():
        track = c.get("track") or []
        people.append({
            "id": cid, "name": c.get("name", cid), "side": c.get("side"), "kind": c.get("kind"),
            "kit": c.get("kit"), "track": track, "health_max": c.get("health_max", len(track)),
            "penalty": wound_penalty(track), "ap_left": c.get("ap_left"), "ap_max": c.get("ap_max"),
            "reserve": c.get("reserve"), "reserve_max": c.get("reserve_max"),
            "reserve_committed": c.get("reserve_committed", 0), "drawn_points": c.get("drawn_points", 0),
            "willpower": c.get("willpower"), "willpower_max": c.get("willpower_max"),
            "conditions": [x.get("name") if isinstance(x, dict) else x for x in c.get("conditions") or []],
            "zone": c.get("zone"), "defense": c.get("defense"), "armor": c.get("armor"), "shield": c.get("shield"),
            "braced": c.get("braced"), "bonus_dice": c.get("bonus_dice", 0), "initiative": c.get("initiative"),
            "scars": c.get("scars", 0), "boons": c.get("boons", 0),
            "patron": c.get("patron"), "favor": c.get("favor", 0), "debt": c.get("debt", 0),
            "weapons": [w.get("name") for w in c.get("weapons") or []], "spells": c.get("spells") or [],
        })
    order = [{"id": i, "name": (combs.get(i) or {}).get("name", i),
              "initiative": (combs.get(i) or {}).get("initiative")} for i in state.get("order") or []]
    data.update({
        "name": state.get("name"), "round": state.get("round"), "scene": state.get("scene") or {},
        "order": order, "clocks": list((state.get("clocks") or {}).values()),
        "attention": state.get("attention", 0), "rolls_made": state.get("rolls", 0),
        "calls": state.get("calls", 0), "notes": (state.get("notes") or [])[-15:],
        "combatants": people, "events": src.events(),
    })
    return data


# --------------------------------------------------------------------------- HTTP
PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wyrd Star GM Viewer</title>
<style>
:root{--bg:#14161b;--panel:#1d2027;--line:#2e333d;--fg:#e4e6eb;--muted:#9097a3;--accent:#d9a441;
--b:#5b8bd9;--w:#d9873b;--s:#d9493b;--ok:#5fb36b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,Segoe UI,sans-serif}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line);background:var(--panel);position:sticky;top:0;z-index:2}
header h1{font-size:16px;margin:0;color:var(--accent)}header .meta{color:var(--muted);font-size:12px}
nav{display:flex;gap:4px;flex-wrap:wrap;margin-left:auto}nav button{background:none;border:1px solid var(--line);color:var(--fg);padding:5px 10px;border-radius:6px;cursor:pointer}
nav button.on{background:var(--accent);color:#111;border-color:var(--accent)}nav button.gm{border-color:var(--s)}
main{padding:16px;max-width:1300px;margin:0 auto}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px}
.card h3{margin:0 0 2px;font-size:15px}.sub{color:var(--muted);font-size:12px}
.row{display:flex;justify-content:space-between;gap:8px;margin-top:6px}.lbl{color:var(--muted)}
.track{display:flex;gap:3px;margin:8px 0 2px;flex-wrap:wrap}.box{width:22px;height:22px;border:1px solid var(--muted);border-radius:3px;display:grid;place-items:center;font-size:11px;font-weight:700}
.box.B{background:var(--b);border-color:var(--b)}.box.W{background:var(--w);border-color:var(--w)}.box.S{background:var(--s);border-color:var(--s)}
.pips{letter-spacing:2px;color:var(--accent)}.pips .off{color:#444a55}
.tag{display:inline-block;background:#3a2f22;color:var(--accent);border-radius:10px;padding:1px 8px;margin:2px 3px 0 0;font-size:12px}
.pen{color:var(--s);font-weight:600}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px;margin-top:12px}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}th{color:var(--muted);font-weight:600}
.clock{display:flex;align-items:center;gap:8px;margin:6px 0}.seg{display:flex;gap:2px}.seg i{width:16px;height:12px;background:#333944;border-radius:2px}.seg i.f{background:var(--accent)}
.att i{width:22px}.att i.f{background:var(--s)}
.muted{color:var(--muted)}.err{background:#4a1f1f;border:1px solid var(--s);padding:8px;border-radius:8px;margin-bottom:12px}
.doc{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:4px 18px 14px;overflow-x:auto}
.doc code,pre{background:#262a33;border-radius:4px;padding:1px 4px}pre{padding:8px;overflow-x:auto}
.side{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}.side button{background:var(--panel);border:1px solid var(--line);color:var(--fg);padding:4px 9px;border-radius:6px;cursor:pointer;font-size:12px}
.side button.on{border-color:var(--accent);color:var(--accent)}
.warn{border:1px solid var(--s);color:#f1b5ad;padding:6px 10px;border-radius:8px;margin-bottom:10px;font-size:12px}
.dice{font-family:Consolas,monospace}
@media(max-width:600px){main{padding:12px 16px}}
</style></head><body>
<header><h1 id="title">Wyrd Star</h1><span class="meta" id="meta"></span>
<nav id="tabs"></nav></header>
<main id="main"><p class="muted">Loading...</p></main>
<script>
let S=null, tab=localStorage.getItem('wv_tab')||'party', sub={snap:'CHARACTER_MECHANICS.md',prof:null,gm:'SEALED_ROLLS.md'}, ver='';
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pips=(n,m)=>m==null?esc(n):'<span class="pips">'+'●'.repeat(Math.max(0,n))+'<span class="off">'+'○'.repeat(Math.max(0,m-n))+'</span></span> <span class="muted">'+n+'/'+m+'</span>';
function tabs(){const t=[['party','Party'],['scene','Scene & Clocks'],['rolls','Rolls'],['snap','Snapshots'],['prof','Profiles']];
 if(S&&S.gm)t.push(['gm','GM view']);
 if(!t.some(x=>x[0]===tab))tab='party';
 document.getElementById('tabs').innerHTML=t.map(([k,v])=>`<button class="${k===tab?'on':''} ${k==='gm'?'gm':''}" onclick="go('${k}')">${v}</button>`).join('');}
function go(k){tab=k;try{localStorage.setItem('wv_tab',k)}catch(e){}render(true);}
function card(c){
 const tr=c.track.map(x=>`<span class="box ${x}">${x}</span>`).join('');
 const cond=c.conditions.length?c.conditions.map(x=>`<span class="tag">${esc(x)}</span>`).join(''):'<span class="muted">none</span>';
 return `<div class="card"><h3>${esc(c.name)}</h3><div class="sub">${esc(c.kit||c.kind||'')} · zone ${esc(c.zone)} · Def ${esc(c.defense)} · Armor ${esc(c.armor)}${c.shield?' · Shield '+esc(c.shield):''}${c.braced?' · <b>Braced</b>':''}</div>
 <div class="track">${tr}</div><div class="sub">Health ${c.track.filter(x=>!x).length}/${c.health_max} unmarked${c.penalty?` · <span class="pen">−${c.penalty} dice</span>`:''}</div>
 <div class="row"><span class="lbl">AP</span><span>${pips(c.ap_left,c.ap_max)}</span></div>
 <div class="row"><span class="lbl">Reserve</span><span>${pips(c.reserve,c.reserve_max)}${c.reserve_committed?` <span class="muted">(${c.reserve_committed} committed)</span>`:''}</span></div>
 ${c.drawn_points?`<div class="row"><span class="lbl">Drawn</span><span>${c.drawn_points}</span></div>`:''}
 <div class="row"><span class="lbl">Willpower</span><span>${pips(c.willpower,c.willpower_max)}</span></div>
 ${c.bonus_dice?`<div class="row"><span class="lbl">Bonus dice</span><span>+${c.bonus_dice}</span></div>`:''}
 ${c.initiative!=null?`<div class="row"><span class="lbl">Initiative</span><span>${esc(c.initiative)}</span></div>`:''}
 ${(c.scars||c.boons)?`<div class="row"><span class="lbl">Scars / Boons</span><span>${c.scars} / ${c.boons}</span></div>`:''}
 ${c.patron?`<div class="row"><span class="lbl">Patron</span><span>${esc(c.patron)} (favor ${c.favor}, debt ${c.debt})</span></div>`:''}
 <div class="row"><span class="lbl">Conditions</span><span>${cond}</span></div>
 <div class="sub" style="margin-top:6px">${esc(c.weapons.join(', '))}${c.spells.length?' · spells: '+esc(c.spells.join(', ')):''}</div></div>`;}
function clocks(){const cl=S.clocks.length?S.clocks.map(c=>`<div class="clock"><span class="seg">${Array.from({length:c.size},(_,i)=>`<i class="${i<c.filled?'f':''}"></i>`).join('')}</span><b>${esc(c.id)}</b><span class="muted">${c.filled}/${c.size}${c.filled>=c.size?' — FULL':''}</span></div>`).join(''):'<p class="muted">No clocks.</p>';
 return `<div class="card"><h3>Clocks</h3>${cl}</div><div class="card"><h3>Attention</h3><div class="clock"><span class="seg att">${Array.from({length:6},(_,i)=>`<i class="${i<S.attention?'f':''}"></i>`).join('')}</span><b>${S.attention}</b><span class="muted">/ 6</span></div></div>`;}
function scenePanel(){const sc=S.scene||{};
 const ord=S.order.length?'<ol>'+S.order.map(o=>`<li>${esc(o.name)}${o.initiative!=null?` <span class="muted">(${esc(o.initiative)})</span>`:''}</li>`).join('')+'</ol>':'<p class="muted">No initiative order (not in an exchange).</p>';
 return `<div class="card"><h3>Scene</h3><div class="row"><span class="lbl">Name</span><span>${esc(sc.name)||'<span class=muted>—</span>'}</span></div><div class="row"><span class="lbl">Goal</span><span>${esc(sc.goal)||'<span class=muted>—</span>'}</span></div><div class="row"><span class="lbl">Round</span><span>${esc(S.round)}</span></div><div class="row"><span class="lbl">Rolls made</span><span>${esc(S.rolls_made)}</span></div></div>
 <div class="card"><h3>Initiative order</h3>${ord}</div>`;}
function events(){const ev=S.events.slice().reverse();
 if(!ev.length)return '<p class="muted">No events.</p>';
 return '<table><tr><th>#</th><th>Tool</th><th>Details</th><th>Rolls</th></tr>'+ev.map(e=>{
  const a=Object.entries(e.args||{}).map(([k,v])=>`${esc(k)}=${esc(typeof v==='object'?JSON.stringify(v):v)}`).join(', ');
  const r=(e.rolls||[]).map(x=>`<div>${x.label?'<b>'+esc(x.label)+'</b> ':''}pool ${esc(x.pool)} vs ${esc(x.difficulty)}: <span class="dice">[${esc((x.dice||[]).join(' '))}]</span> → ${esc(x.successes)} succ, margin ${esc(x.margin)}, <b>${esc(x.outcome)}</b>${x.snag?' <span class="pen">snag</span>':''}</div>`).join('');
  const s=(e.sealed_refs||[]).map(x=>`<div class="muted">sealed roll ${esc(x)} (result not shown)</div>`).join('');
  return `<tr><td>${esc(e.seq)}</td><td>${esc(e.tool)}</td><td class="muted">${a}</td><td>${r}${s}${(!r&&!s)?'<span class=muted>—</span>':''}</td></tr>`}).join('')+'</table>';}
async function doc(group,name){const r=await fetch(`/doc?group=${group}&name=${encodeURIComponent(name)}`);return r.ok?await r.text():'<p class="muted">Not available.</p>';}
function sidebar(list,cur,key){return '<div class="side">'+list.map(n=>`<button class="${n===cur?'on':''}" onclick="sub['${key}']='${n}';render(true)">${esc(n.replace(/\.md$/,''))}</button>`).join('')+'</div>';}
async function render(force){
 tabs(); const m=document.getElementById('main'); if(!S)return;
 document.getElementById('title').textContent='Wyrd Star — '+(S.name||'no session');
 document.getElementById('meta').textContent=`round ${S.round??'—'} · ${S.calls??0} engine calls · updated ${new Date().toLocaleTimeString()}`;
 const err=S.error?`<div class="err">${esc(S.error)}</div>`:'';
 const y=window.scrollY;
 if(tab==='party'){const party=(S.combatants||[]).filter(c=>c.side==='party'),oth=(S.combatants||[]).filter(c=>c.side!=='party');
  m.innerHTML=err+`<div class="grid">${party.map(card).join('')}</div><div class="cols">${scenePanel()}${clocks()}</div>`+(oth.length?`<h3>Other combatants</h3><div class="grid">${oth.map(card).join('')}</div>`:'');}
 else if(tab==='scene'){const notes=(S.notes||[]).length?'<ul>'+S.notes.slice().reverse().map(n=>`<li><b>${esc(n.kind)}</b> ${esc(n.text)} <span class=muted>(${esc(n.scene||'')} r${esc(n.round)})</span></li>`).join('')+'</ul>':'<p class="muted">No notes.</p>';
  m.innerHTML=err+`<div class="cols">${scenePanel()}${clocks()}<div class="card"><h3>Notes</h3>${notes}</div></div>`;}
 else if(tab==='rolls'){m.innerHTML=err+`<div class="card"><h3>Recent engine events (newest first)</h3>${events()}</div>`;}
 else if(tab==='snap'){m.innerHTML=sidebar(S.snapshots,sub.snap,'snap')+`<div class="doc">${await doc('snapshot',sub.snap)}</div>`;}
 else if(tab==='prof'){if(!sub.prof||!S.profiles.includes(sub.prof))sub.prof=S.profiles[0];
  m.innerHTML=sidebar(S.profiles,sub.prof,'prof')+(sub.prof?`<div class="doc">${await doc('profile',sub.prof)}</div>`:'<p class=muted>No profiles.</p>');}
 else if(tab==='gm'){m.innerHTML=`<div class="warn">GM eyes only — do not share this tab with players.</div>`+sidebar(S.gm_files,sub.gm,'gm')+`<div class="doc">${await doc('gm',sub.gm)}</div>`;}
 if(!force)window.scrollTo(0,y);}
async function poll(){try{const r=await fetch('/api/state',{cache:'no-store'});const d=await r.json();
 if(d.version!==ver){ver=d.version;S=d;render(false);}}catch(e){document.getElementById('meta').textContent='viewer server not reachable';}}
poll();setInterval(poll,2500);
</script></body></html>"""


def make_handler(src):
    class H(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype):
            b = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            u = urlparse(self.path)
            if u.path in ("/", "/index.html"):
                return self._send(200, PAGE, "text/html")
            if u.path == "/api/state":
                return self._send(200, json.dumps(summarize(src)), "application/json")
            if u.path == "/doc":
                q = parse_qs(u.query)
                group, name = q.get("group", [""])[0], q.get("name", [""])[0]
                text = src.doc(group, name)
                if text is None and not (group == "gm" and not src.gm_enabled):
                    return self._send(200, md_to_html(None), "text/html")
                if text is None:
                    return self._send(404, "not available", "text/plain")
                return self._send(200, md_to_html(text), "text/html")
            return self._send(404, "not found", "text/plain")

        def log_message(self, *a):
            pass

    return H


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-only Wyrd Star campaign viewer (player-safe views).")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--root", default=DEFAULT_ROOT, help="project root (default: parent of tools/)")
    ap.add_argument("--gm-dir", default=None, help="override the GM files folder (for testing)")
    ap.add_argument("--open", action="store_true", help="open the page in the default browser")
    a = ap.parse_args(argv)
    src = Sources(os.path.abspath(a.root), False, a.gm_dir)   # tester pack: the GM tab is disabled
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(src))
    url = "http://127.0.0.1:%d/" % a.port
    print("Wyrd Star viewer (read-only) at %s  [GM tab %s]  Ctrl+C to stop." % (url, "off"))
    sys.stdout.flush()
    if a.open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
