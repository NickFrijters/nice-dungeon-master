#!/usr/bin/env python3
"""
session_summary.py — the end-of-session summary page, to share with the table.

At the end of an evening the DM writes what happened and what is still open;
this script adds the parts that must never be guessed (who got XP and how
much, the party's level and XP now) from the files, and writes one
self-contained page per session:

    <campaign>/summaries/session-<N>.html   (open it, print it, send it)
    <campaign>/summaries/session-<N>.json   (the same data, for later sessions)

The display serves the newest one at /summary/<campaign> (also to the other
devices on the network, so the friends can open it on their phone), with
"Save as file" and "Print / PDF" buttons. The Main Menu shows a
"Last session" button on each campaign that has one.

CLI:
    python3 session_summary.py write --campaign NAME --json '{...}'
    python3 session_summary.py write --campaign NAME --json-file story.json
    python3 session_summary.py latest --campaign NAME     # path of the newest page

The JSON the DM supplies (all text is the DM's own words; only "story" is
required):
    {
      "title":      "The kobold warren",                 # short headline
      "story":      "Three to six sentences ...",        # what happened (a string, or a list of paragraphs)
      "highlights": ["Dagna's natural 20 on the door"],  # memorable moments (optional)
      "loose_ends": ["Who paid the kobolds?"],           # open threads for next time
      "next_time":  "The trail leads to ...",            # one-line teaser (optional)
      "location":   "Phandalin",                         # where the party stopped (optional)
      "in_world_date": "3 Mirtul",                       # (optional)
      "session":    4                                    # default: state.md Session count
    }

XP: every award in <campaign>/xp-ledger.jsonl (written by xp.py award) made
after the previous session's summary is counted for this one. Zero LLM.
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import pathlib
import re
import sys

try:
    from paths import find_campaign
except ImportError:  # pragma: no cover - allow standalone import
    find_campaign = None  # type: ignore

SUMMARY_DIR = "summaries"
_SESSION_COUNT = re.compile(r"\*\*Session count:\*\*\s*(\d+)", re.IGNORECASE)
_FILE = re.compile(r"session-(\d+)\.json$")


# ── reading the campaign ─────────────────────────────────────────────────────


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _parse_time(s: str):
    try:
        t = datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=datetime.timezone.utc)
    return t


def session_count(camp: pathlib.Path) -> int:
    state = camp / "state.md"
    if not state.exists():
        return 0
    m = _SESSION_COUNT.search(state.read_text(encoding="utf-8", errors="replace"))
    return int(m.group(1)) if m else 0


def read_party(camp: pathlib.Path) -> list:
    """Name, level, XP and max HP of every character sheet in the campaign."""
    out = []
    char_dir = camp / "characters"
    if not char_dir.is_dir():
        return out
    for sheet in sorted(char_dir.glob("*.md")):
        text = sheet.read_text(encoding="utf-8", errors="replace")
        name_m = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
        name = name_m.group(1).strip() if name_m else sheet.stem
        name = re.sub(r"^(Character(?: Sheet)?\s*[:—-]\s*)", "", name, flags=re.IGNORECASE)
        lvl = re.search(r"\*\*Level:\*\*\s*(\d+)", text)
        xp = re.search(r"\*\*XP:\*\*\s*(\d+)", text)
        hp = re.search(r"\*\*HP:\*\*\s*(\d+)\s*/\s*(\d+)", text)
        cls = re.search(r"\*\*Class:\*\*\s*([^|\n*]+)", text)
        out.append({
            "name": name,
            "class": cls.group(1).strip() if cls else "",
            "level": int(lvl.group(1)) if lvl else None,
            "xp": int(xp.group(1)) if xp else None,
            "max_hp": int(hp.group(2)) if hp else None,
        })
    return out


def read_ledger(camp: pathlib.Path) -> list:
    path = camp / "xp-ledger.jsonl"
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue
    return rows


def _summaries(camp: pathlib.Path) -> dict:
    """{session number: path to its .json} for every summary already written."""
    d = camp / SUMMARY_DIR
    found = {}
    if d.is_dir():
        for p in d.glob("session-*.json"):
            m = _FILE.search(p.name)
            if m:
                found[int(m.group(1))] = p
    return found


def xp_window_start(camp: pathlib.Path, session: int):
    """When the previous session's summary was made (None: count every award)."""
    best = None
    for n, p in _summaries(camp).items():
        if n >= session:
            continue
        try:
            t = _parse_time(json.loads(p.read_text(encoding="utf-8")).get("generated_at", ""))
        except (OSError, ValueError):
            t = None
        if t and (best is None or t > best):
            best = t
    return best


def xp_awards(camp: pathlib.Path, since) -> list:
    """Per character: total XP awarded after `since`, with the reasons given."""
    per: dict = {}
    for row in read_ledger(camp):
        t = _parse_time(row.get("at", ""))
        if since is not None and (t is None or t <= since):
            continue
        name = str(row.get("character", "")).strip()
        if not name:
            continue
        try:
            amount = int(row.get("awarded", 0))
        except (TypeError, ValueError):
            continue
        e = per.setdefault(name, {"name": name, "xp": 0, "reasons": [], "total_after": None})
        e["xp"] += amount
        note = str(row.get("note", "") or "").strip()
        if note and note not in e["reasons"]:
            e["reasons"].append(note)
        if row.get("total_after") is not None:
            e["total_after"] = row.get("total_after")
    return sorted(per.values(), key=lambda e: e["name"].lower())


# ── building the summary ─────────────────────────────────────────────────────


def _text_list(v) -> list:
    if v is None:
        return []
    if isinstance(v, str):
        v = [v]
    return [str(x).strip() for x in v if str(x).strip()]


def build(camp: pathlib.Path, given: dict) -> dict:
    story = _text_list(given.get("story") or given.get("happened"))
    if not story:
        raise ValueError('the summary needs a "story": what happened this session')
    try:
        session = int(given.get("session") or 0)
    except (TypeError, ValueError):
        session = 0
    if session <= 0:
        session = max(session_count(camp), 1)
    since = xp_window_start(camp, session)
    return {
        "campaign": camp.name,
        "session": session,
        "title": str(given.get("title") or "").strip() or f"Session {session}",
        "story": story,
        "highlights": _text_list(given.get("highlights")),
        "loose_ends": _text_list(given.get("loose_ends")),
        "next_time": str(given.get("next_time") or "").strip(),
        "location": str(given.get("location") or "").strip(),
        "in_world_date": str(given.get("in_world_date") or "").strip(),
        "played_on": datetime.date.today().isoformat(),
        "generated_at": _now_iso(),
        "xp": xp_awards(camp, since),
        "party": read_party(camp),
    }


# ── the page ─────────────────────────────────────────────────────────────────

_CSS = """
:root { --bg:#16130f; --panel:#221d17; --line:#3a3128; --ink:#efe6d6; --dim:#b3a58f; --gold:#d9b25f; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font:17px/1.55 Georgia, 'Times New Roman', serif; }
main { max-width:760px; margin:0 auto; padding:28px 20px 48px; }
.kicker { color:var(--gold); letter-spacing:.12em; text-transform:uppercase; font:600 .8rem system-ui, sans-serif; }
h1 { font-size:2rem; line-height:1.2; margin:.2em 0 .1em; }
.meta { color:var(--dim); font:.95rem system-ui, sans-serif; margin-bottom:22px; }
section { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 20px; margin:16px 0; }
h2 { font:600 1rem system-ui, sans-serif; color:var(--gold); margin:0 0 8px; letter-spacing:.04em; }
p { margin:.4em 0; }
ul { margin:.2em 0; padding-left:1.2em; }
li { margin:.25em 0; }
table { width:100%; border-collapse:collapse; font:.95rem system-ui, sans-serif; }
th, td { text-align:left; padding:6px 8px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--dim); font-weight:600; }
th.num, td.num { text-align:right; white-space:nowrap; }
.why { color:var(--dim); font-size:.85rem; }
.teaser { font-style:italic; }
.tools { display:flex; gap:8px; flex-wrap:wrap; margin:0 0 18px; }
.tools button, .tools a { font:600 .9rem system-ui, sans-serif; color:var(--bg); background:var(--gold);
  border:0; border-radius:8px; padding:8px 14px; cursor:pointer; text-decoration:none; }
.tools .note { color:var(--dim); font:.85rem system-ui, sans-serif; align-self:center; }
footer { color:var(--dim); font:.8rem system-ui, sans-serif; text-align:center; margin-top:28px; }
@media print {
  :root { --bg:#fff; --panel:#fff; --line:#ccc; --ink:#111; --dim:#555; --gold:#7a5a12; }
  .tools { display:none; }
  section { break-inside:avoid; }
}
"""

# Only works when the page comes from the display (the buttons hide in a saved file).
_JS = """
(function () {
  var bar = document.getElementById('tools');
  if (location.protocol === 'file:' || !bar) { if (bar) bar.remove(); return; }
  var note = document.getElementById('tools-note');
  document.getElementById('copy-link').onclick = function () {
    var url = location.href.split('?')[0];
    if (navigator.share) { navigator.share({title: document.title, url: url}).catch(function () {}); return; }
    var done = function () { note.textContent = 'Link copied. Friends on the same Wi-Fi can open it.'; };
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { note.textContent = url; });
    else note.textContent = url;
  };
  document.getElementById('print').onclick = function () { window.print(); };
})();
"""


def _esc(s) -> str:
    return html.escape(str(s), quote=True)


def _fmt_xp(n) -> str:
    try:
        return f"{int(n):,}".replace(",", " ")
    except (TypeError, ValueError):
        return "?"


def render_html(s: dict) -> str:
    camp_title = s["campaign"].replace("-", " ").replace("_", " ").title()
    meta = [f"Session {s['session']}", f"played {s['played_on']}"]
    if s.get("location"):
        meta.append(s["location"])
    if s.get("in_world_date"):
        meta.append(s["in_world_date"])
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{_esc(camp_title)} · {_esc(s['title'])}</title>",
        f"<style>{_CSS}</style></head><body><main>",
        '<div class="tools" id="tools"><button type="button" id="copy-link">Share link</button>'
        f'<a href="?download=1" download="{_esc(s["campaign"])}-session-{int(s["session"])}.html">Save as file</a>'
        '<button type="button" id="print">Print / PDF</button><span class="note" id="tools-note"></span></div>',
        f'<div class="kicker">{_esc(camp_title)}</div>',
        f"<h1>{_esc(s['title'])}</h1>",
        f'<div class="meta">{" · ".join(_esc(m) for m in meta)}</div>',
        "<section><h2>What happened</h2>",
        *(f"<p>{_esc(p)}</p>" for p in s["story"]),
        "</section>",
    ]
    if s.get("highlights"):
        parts += ["<section><h2>Moments to remember</h2><ul>",
                  *(f"<li>{_esc(h)}</li>" for h in s["highlights"]), "</ul></section>"]

    parts.append("<section><h2>Experience</h2>")
    if s.get("xp"):
        parts.append("<table><tr><th>Who</th><th>Why</th><th class=\"num\">XP</th></tr>")
        for e in s["xp"]:
            why = "; ".join(e.get("reasons") or []) or "&nbsp;"
            why = _esc(why) if e.get("reasons") else why
            parts.append(f"<tr><td>{_esc(e['name'])}</td><td class=\"why\">{why}</td>"
                         f"<td class=\"num\">+{_fmt_xp(e['xp'])}</td></tr>")
        parts.append("</table>")
    else:
        parts.append("<p>No XP was awarded this session.</p>")
    parts.append("</section>")

    if s.get("party"):
        parts.append("<section><h2>The party now</h2><table>"
                     "<tr><th>Hero</th><th class=\"num\">Level</th><th class=\"num\">XP</th></tr>")
        for c in s["party"]:
            who = _esc(c["name"]) + (f' <span class="why">{_esc(c["class"])}</span>' if c.get("class") else "")
            lvl = c["level"] if c.get("level") is not None else "?"
            xp = _fmt_xp(c["xp"]) if c.get("xp") is not None else "?"
            parts.append(f"<tr><td>{who}</td><td class=\"num\">{lvl}</td><td class=\"num\">{xp}</td></tr>")
        parts.append("</table></section>")

    parts.append("<section><h2>Loose ends</h2>")
    if s.get("loose_ends"):
        parts += ["<ul>", *(f"<li>{_esc(x)}</li>" for x in s["loose_ends"]), "</ul>"]
    else:
        parts.append("<p>Nothing left open. A clean slate next time.</p>")
    if s.get("next_time"):
        parts.append(f'<p class="teaser">Next time: {_esc(s["next_time"])}</p>')
    parts.append("</section>")

    parts += ["<footer>Written by your Dungeon Master</footer>",
              f"</main><script>{_JS}</script></body></html>"]
    return "\n".join(parts) + "\n"


# ── files ────────────────────────────────────────────────────────────────────


def write(camp: pathlib.Path, given: dict) -> pathlib.Path:
    s = build(camp, given)
    d = camp / SUMMARY_DIR
    d.mkdir(parents=True, exist_ok=True)
    base = d / f"session-{s['session']}"
    for suffix, text in ((".json", json.dumps(s, indent=2, ensure_ascii=False)),
                         (".html", render_html(s))):
        tmp = base.with_suffix(suffix + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(base.with_suffix(suffix))
    return base.with_suffix(".html")


def latest(camp: pathlib.Path):
    """(session number, path to the .html) of the newest summary, or None."""
    for n in sorted(_summaries(camp), reverse=True):
        page = camp / SUMMARY_DIR / f"session-{n}.html"
        if page.exists():
            return n, page
    return None


# ── CLI ──────────────────────────────────────────────────────────────────────


def _resolve(name: str) -> pathlib.Path:
    if find_campaign is None:
        raise RuntimeError("paths.find_campaign unavailable; run from the skill's scripts folder")
    camp = find_campaign(name)
    if not camp.is_dir():
        raise SystemExit(f"session_summary: campaign not found: {name}")
    return camp


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="session_summary", description=__doc__.split("\n", 2)[1])
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write", help="write this session's summary page")
    w.add_argument("--campaign", required=True)
    src = w.add_mutually_exclusive_group(required=True)
    src.add_argument("--json", help="the DM's part as JSON (see the module doc)")
    src.add_argument("--json-file", help="read the DM's part from this file")
    l = sub.add_parser("latest", help="print the newest summary page's path")
    l.add_argument("--campaign", required=True)
    args = p.parse_args(argv)

    camp = _resolve(args.campaign)
    if args.cmd == "latest":
        hit = latest(camp)
        if not hit:
            print("# no summary yet", file=sys.stderr)
            return 1
        print(hit[1])
        return 0

    raw = args.json if args.json is not None else pathlib.Path(args.json_file).read_text(encoding="utf-8")
    try:
        given = json.loads(raw)
    except ValueError as exc:
        print(f"session_summary: that is not valid JSON: {exc}", file=sys.stderr)
        return 2
    if not isinstance(given, dict):
        print("session_summary: the JSON must be an object", file=sys.stderr)
        return 2
    try:
        page = write(camp, given)
    except ValueError as exc:
        print(f"session_summary: {exc}", file=sys.stderr)
        return 2
    s = json.loads(page.with_suffix(".json").read_text(encoding="utf-8"))
    xp = ", ".join(f"{e['name']} +{e['xp']}" for e in s["xp"]) or "none"
    print(f"SUMMARY session {s['session']} → {page}")
    print(f"XP this session: {xp}")
    print(f"On the display: http://localhost:5001/summary/{camp.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
