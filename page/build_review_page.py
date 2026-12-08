#!/usr/bin/env python3
"""Build the review page a designer opens.

Plain words: turns review.json into one self-contained HTML page with five tabs
(Summary, Your decisions, Problems found, Checked by the agent, For other people).
The designer taps their answers and copies one reply to paste on the Linear ticket.

Usage: build_review_page.py <review.json> [out.html]
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from visuals import Painter, CSS as VCSS  # noqa: E402

SEV = {"blocker": ("Blocker", "#B00020", "#FDE7EA"), "high": ("High", "#C2410C", "#FFEDD5"),
       "medium": ("Medium", "#8A6D00", "#FEF6D8"), "nit": ("Nit", "#5C5470", "#F1EEF5")}
RES = {"pass": ("Passed", "#00804A", "#E3F6EC"), "fail": ("Problem", "#B00020", "#FDE7EA"),
       "cannot_tell": ("Can't tell", "#5C5470", "#F1EEF5"), "for_designer": ("For you", "#4B2BB3", "#ECE7FF")}
VERDICT = {"ready_to_sign": ("Ready to sign", "#00804A", "No serious problems open. Check your decisions, then approve."),
           "changes_needed": ("Changes needed", "#C2410C", "Some problems should be fixed before sign-off, or accepted by you."),
           "blocked": ("Blocked", "#B00020", "A serious problem is open. It must be fixed before sign-off.")}
AREAS = {"P": "The problem and the goal", "S": "Does the solution fit", "J": "The journey", "U": "Unusual situations",
         "W": "Messages and words", "D": "Decisions and risks", "G": "Patterns and look", "T": "Look and feel, sign-off",
         "C": "Built what was agreed", "V": "Screens are correct", "H": "Ready to hand over"}


def e(x):
    return html.escape(str(x if x is not None else ""))


def chip(label, fg, bg):
    return f'<span class="chip" style="color:{fg};background:{bg}">{e(label)}</span>'


def checks_titles():
    md = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference", "review-checks.md")
    t = {}
    import re
    for line in open(md, encoding="utf-8"):
        m = re.match(r"\|\s*(R[13]-[A-Z]+\d+)\s*\|\s*(.+?)\s*\|", line)
        if m:
            t[m.group(1)] = re.sub(r"\*\*(.+?)\*\*", r"\1", m.group(2))
    return t


def build(r):
    titles = checks_titles()
    P = Painter(r.get("screens", []))
    open_f = [f for f in r["findings"] if f.get("status", "open") == "open"]
    mine = [f for f in open_f if f.get("decider") != "other"]
    cnt = {s: sum(1 for f in mine if f["severity"] == s) for s in SEV}
    n_other = len(open_f) - len(mine)
    passed = [c for c in r["checks"] if c["result"] == "pass"]
    v_label, v_col, v_text = VERDICT[r["verdict"]]
    ctx = r["context"]
    rev_name = "Review 1 · Agree the solution" if r["review"] == "R1" else "Review 3 · Final approval"

    # Summary: the top problems, as pictures
    top = sorted(mine, key=lambda f: list(SEV).index(f["severity"]))[:6]
    gal = []
    for f in top:
        sl, sf, sb = SEV[f["severity"]]
        th = P.thumb(f.get("visual")) or '<div class="ph s gap"><span>No screen</span></div>'
        gal.append(f'<a class="gi" href="#{e(f["id"])}" data-go="{e(f["id"])}">{th}<div>{chip(sl, sf, sb)}<p>{e(f["what"])}</p></div></a>')
    gallery = (f'<h2 class="sh">Top problems at a glance</h2><div class="gal">{"".join(gal)}</div>') if gal else ""

    # Summary
    jobs = ctx.get("jobs", {})
    summary = f'''
<div class="verdict" style="border-color:{v_col}"><div><div class="vl" style="color:{v_col}">{e(v_label)}</div><p>{e(v_text)}</p></div>
<div class="counts">{''.join(f'<div><b style="color:{SEV[s][1]}">{cnt[s]}</b><span>{SEV[s][0]}</span></div>' for s in SEV)}<div><b style="color:#00804A">{len(passed)}</b><span>Checks passed</span></div><div><b style="color:#4B2BB3">{len(r["questions"])}</b><span>Your decisions</span></div><div><b style="color:#C2410C">{n_other}</b><span>For others</span></div></div></div>
<p class="sum">{e(r.get("summary",""))}</p>
{gallery}
<h2 class="sh">The problem this solves</h2>
<div class="grid">
 <div class="card"><h3>The customer</h3><p>{e(ctx.get("customer"))}</p></div>
 <div class="card"><h3>The problem</h3><p>{e(ctx.get("problem"))}</p>{f'<p class="mute"><b>Cause:</b> {e(ctx.get("cause"))}</p>' if ctx.get("cause") else ""}</div>
 <div class="card"><h3>The goal</h3><p>{e(ctx.get("goal"))}</p></div>
 <div class="card"><h3>Jobs to be done</h3><ul>{''.join(f"<li><b>{k.title()}:</b> {e(v)}</li>" for k, v in jobs.items() if v)}</ul></div>
</div>
{f'<div class="card chain"><h3>How the solution moves the goal</h3><p>{e(ctx.get("chain"))}</p></div>' if ctx.get("chain") else ""}
<p class="mute small">Reviewed: {e(r.get("version"))} · {e(r.get("reviewed_at",""))} · Sources: {e(", ".join(s.get("name","") + (" (" + s.get("ref","") + ")" if s.get("ref") else "") for s in r.get("sources", [])))}</p>'''

    # Decisions
    qs = []
    for q in r["questions"]:
        rows = "".join(
            f'<tr><th>{lab}</th>' + "".join(f"<td>{e(o.get(key))}</td>" for o in q["options"]) + "</tr>"
            for lab, key in [("Goal", "goal"), ("Customer effort", "customer_effort"), ("Risk", "risk"), ("Team effort", "team_effort")])
        head = "".join(
            f'<th class="{"sug" if o["key"] == q["suggested"] else ""}"><label><input type="radio" name="{e(q["id"])}" value="{e(o["key"])}" {"checked" if o["key"] == q["suggested"] else ""}> {e(o["key"])}. {e(o["label"])}{" <em>(suggested)</em>" if o["key"] == q["suggested"] else ""}</label></th>'
            for o in q["options"])
        about = q.get("about", "")
        qv = P.visual(q.get("visual"), size="s") if q.get("visual") else ""
        qs.append(f'''<div class="q" id="{e(q["id"])}"><div class="qh"><b>{e(q["id"])}</b> {e(q["text"])}</div>{f'<div class="qv">{qv}</div>' if qv else ''}
<div class="scroll"><table class="opt"><tr><th></th>{head}</tr>{rows}</table></div>
<p class="why"><b>Why:</b> {e(q["why"])}</p><p class="mute small">About: {e(about)} {e(titles.get(about, ""))}{" · for: " + e(q.get("for")) if q.get("for") and q.get("for") != "designer" else ""}</p></div>''')
    reply = f'''<div class="reply"><h3>Your reply</h3><p class="mute">Pick your answers above (the suggested ones are already picked), then copy and paste this on the review ticket.</p>
<label class="ap"><input type="radio" name="_sign" value="Approve" {"checked" if r["verdict"] == "ready_to_sign" else ""}> Approve</label>
<label class="ap"><input type="radio" name="_sign" value="Approve after the High items are fixed" {"checked" if r["verdict"] == "changes_needed" else ""}> Approve after the High items are fixed</label>
<label class="ap"><input type="radio" name="_sign" value="Changes needed" {"checked" if r["verdict"] == "blocked" else ""}> Changes needed</label>
<textarea id="note" placeholder="Anything to change? (optional)"></textarea>
<pre id="out"></pre><button id="copy" type="button">Copy my reply</button> <span id="st" role="status"></span></div>'''
    decisions = ("".join(qs) if qs else '<p class="mute">Nothing for you to decide. Check the problems, then sign.</p>') + reply

    # Problems: picture first, two short lines, detail folded
    fl = []
    order = lambda f: (f.get("status", "open") != "open", f.get("decider") == "other", list(SEV).index(f["severity"]))
    for f in sorted(r["findings"], key=order):
        st = f.get("status", "open")
        if st == "dropped":
            continue
        sl, sf, sb = SEV[f["severity"]]
        dec = {"agent": "Agent checked", "designer": "You decide", "other": "For " + (f.get("owner") or "another owner")}[f["decider"]]
        vis = P.visual(f.get("visual"))
        state = "" if st == "open" else f'<span class="chip" style="color:#00804A;background:#E3F6EC">{"Fixed" if st == "fixed" else "Accepted"}</span> '
        more = f'''<details class="more"><summary>Evidence and detail</summary><dl>{f'<dt>Detail</dt><dd>{e(f["detail"])}</dd>' if f.get("detail") else ''}
<dt>Rule</dt><dd>{e(f.get("rule") or titles.get(f["check"], ""))}</dd><dt>Where</dt><dd>{e(", ".join(f.get("where") or []))}</dd>
<dt>Evidence</dt><dd>{e(" · ".join(f.get("evidence") or []))}</dd>{f'<dt>Fixed by</dt><dd>{e(f["fixed_by"])}</dd>' if f.get("fixed_by") else ''}<dt>How sure</dt><dd>{e(f.get("sure"))}%</dd></dl></details>'''
        fl.append(f'''<article class="pc{' done' if st != 'open' else ''}{' other' if f['decider']=='other' else ''}{' wide' if (f.get('visual') or {}).get('kind')=='flow' else ''}" id="{e(f["id"])}">
<div class="pv">{vis or '<div class="novis">No screen shows this: it is about the plan, not a screen.</div>'}</div>
<div class="pt"><div class="ph1">{state}{chip(sl, sf, sb)} <span class="mute small">{e(dec)} · {e(f["id"])}</span></div>
<h3 class="pw">{e(f["what"])}</h3><p class="py">{e(f["why"])}</p>{f'<p class="pf"><b>Fix:</b> {e(f["suggestion"])}</p>' if f.get("suggestion") else ''}{more}</div></article>''')
    problems = "".join(fl) or '<p class="mute">No problems found.</p>'

    # Checks by area
    groups = {}
    for c in r["checks"]:
        a = c["id"].split("-")[1].rstrip("0123456789")
        groups.setdefault(a, []).append(c)
    ck = []
    for a, cs in groups.items():
        rows = "".join(
            f'<tr><td>{chip(*RES[c["result"]])}</td><td><b>{e(c["id"])}</b> {e(titles.get(c["id"], ""))}<div class="mute small">{e(c.get("note", ""))}{(" · Evidence: " + e(", ".join(c.get("evidence", [])))) if c.get("evidence") else ""}</div></td></tr>'
            for c in cs)
        ok = sum(1 for c in cs if c["result"] == "pass")
        ck.append(f'<h3 class="area">{e(AREAS.get(a, a))} <span class="mute small">{ok} of {len(cs)} passed</span></h3><div class="scroll"><table class="ck">{rows}</table></div>')
    checks = "".join(ck)

    oc = []
    for o in r.get("for_others", []):
        d = f'<p class="mute small">Draft message: {e(o["draft"])}</p>' if o.get("draft") else ""
        oc.append(f'<div class="card"><h3>For {e(o.get("to"))}</h3><p>{e(o.get("what"))}</p>{d}</div>')
    others = "".join(oc) or '<p class="mute">Nothing for other people.</p>'

    qids = json.dumps([q["id"] for q in r["questions"]])
    title = f'{rev_name}: {r["title"]}'
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<style>
:root{{--ink:#161021;--mute:#5c5470;--line:#e7e1ee;--card:#faf7fc;--pink:#D9008D;--pinks:#FFE3F4;--lav:#F7F3FA}}
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Noto Sans Devanagari",sans-serif;color:var(--ink);background:#fff}}
header{{padding:28px max(4vw,16px) 8px;max-width:1080px;margin:auto}}.eyebrow{{color:var(--pink);font-weight:700;font-size:13px;letter-spacing:.04em;text-transform:uppercase}}
h1{{font-size:clamp(24px,4vw,34px);line-height:1.2;margin:6px 0}}h3{{margin:0 0 6px;font-size:16px}}
nav{{position:sticky;top:0;background:#fff;border-bottom:1px solid var(--line);z-index:3}}nav div{{max-width:1080px;margin:auto;display:flex;gap:4px;overflow-x:auto;padding:8px max(4vw,16px)}}
nav button{{flex:none;font:inherit;font-size:14px;border:0;background:none;padding:8px 14px;border-radius:999px;cursor:pointer;color:var(--ink)}}nav button[aria-selected=true]{{background:var(--pink);color:#fff;font-weight:700}}
main{{max-width:1080px;margin:auto;padding:20px max(4vw,16px) 60px}}section[hidden]{{display:none}}
.verdict{{display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;align-items:center;border:2px solid;border-radius:16px;padding:18px 20px;background:#fff}}.vl{{font-size:24px;font-weight:800}}.verdict p{{margin:2px 0 0;color:var(--mute)}}
.counts{{display:flex;flex-wrap:wrap;gap:16px}}.counts div{{text-align:center;min-width:64px}}.counts b{{display:block;font-size:24px}}.counts span{{font-size:12px;color:var(--mute)}}
.sum{{font-size:17px;margin:18px 0}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin-bottom:12px}}.card p,.card ul{{margin:0}}.card ul{{padding-left:18px}}.chain{{border-left:4px solid var(--pink)}}
.mute{{color:var(--mute)}}.small{{font-size:13px}}.chip{{display:inline-block;font-size:12px;font-weight:700;padding:2px 9px;border-radius:999px;white-space:nowrap}}
.q{{border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin-bottom:14px}}.qh{{font-size:17px;margin-bottom:10px}}.qh b{{color:var(--pink);margin-right:4px}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%}}.opt th,.opt td{{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top;font-size:14px;min-width:140px}}.opt tr:first-child th{{background:var(--lav)}}.opt th.sug{{background:var(--pinks)}}.opt th:first-child{{min-width:110px;background:#fff;color:var(--mute);font-weight:600}}
.opt label{{cursor:pointer;display:block}}.why{{margin:10px 0 2px}}
.reply{{background:var(--lav);border-radius:16px;padding:16px 18px;margin-top:18px}}.ap{{display:block;margin:4px 0;cursor:pointer}}textarea{{width:100%;min-height:64px;margin:10px 0;font:inherit;padding:10px;border:1px solid var(--line);border-radius:10px}}
pre{{white-space:pre-wrap;background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:14px}}#copy{{font:inherit;font-weight:700;border:0;border-radius:12px;padding:12px 22px;background:var(--pink);color:#fff;cursor:pointer;min-height:48px}}
details.f{{border:1px solid var(--line);border-radius:12px;margin-bottom:10px;background:#fff}}details.f summary{{padding:12px 14px;cursor:pointer;list-style:none}}details.f summary::-webkit-details-marker{{display:none}}details.f.closed{{opacity:.6}}
dl{{margin:0;padding:0 14px 12px;display:grid;grid-template-columns:130px 1fr;gap:6px 12px;font-size:14px}}dt{{color:var(--mute);font-weight:600}}dd{{margin:0}}
@media(max-width:560px){{dl{{grid-template-columns:1fr}}dt{{margin-top:6px}}}}
h3.area{{margin:22px 0 8px}}
.sh{{font-size:19px;margin:26px 0 10px}}
.gal{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}}
.gi{{display:flex;gap:12px;align-items:flex-start;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:14px;padding:12px;background:#fff}}.gi:hover{{border-color:var(--pink)}}.gi .ph.s{{width:110px;flex:none}}.gi p{{margin:6px 0 0;font-size:14px;font-weight:600}}
.pc{{display:grid;grid-template-columns:minmax(0,auto) minmax(0,1fr);gap:22px;border:1px solid var(--line);border-radius:16px;padding:18px;margin-bottom:16px;background:#fff}}
.pc.wide{{grid-template-columns:1fr}}.pc.wide .pv{{max-width:none}}.pc.done{{opacity:.6}}.pc.other{{background:var(--card)}}.pv{{min-width:0;max-width:640px}}
.pw{{font-size:18px;line-height:1.35;margin:8px 0 6px}}.py{{margin:0 0 8px;color:var(--mute)}}.pf{{margin:0 0 8px}}
.novis{{width:220px;padding:16px;border:1px dashed var(--line);border-radius:12px;color:var(--mute);font-size:14px}}
details.more summary{{cursor:pointer;color:var(--pink);font-size:14px;font-weight:600}}details.more dl{{padding:8px 0 0}}
.qv{{margin:4px 0 12px}}
@media(max-width:760px){{.pc{{grid-template-columns:1fr}}}}
{VCSS}{P.style()}.ck td{{border-top:1px solid var(--line);padding:9px 8px;vertical-align:top;font-size:14px}}.ck td:first-child{{width:110px}}
</style></head><body>
<header><div class="eyebrow">Design review · {e(rev_name)}</div><h1>{e(r["title"])}</h1><p class="mute">{e(r["app"])} · {e(r["version"])}</p></header>
<nav><div role="tablist">
<button role="tab" aria-selected="true" data-t="s">Summary</button><button role="tab" data-t="d">Your decisions ({len(r["questions"])})</button>
<button role="tab" data-t="p">Problems found ({len(open_f)})</button><button role="tab" data-t="c">Checked by the agent ({len(passed)})</button><button role="tab" data-t="o">For other people ({len(r.get("for_others", []))})</button></div></nav>
<main>
<section id="s">{summary}</section><section id="d" hidden>{decisions}</section><section id="p" hidden>{problems}</section>
<section id="c" hidden><p class="mute">Every check, its result and its evidence. Passed checks were measured by the agent; you do not need to redo them.</p>{checks}</section>
<section id="o" hidden><p class="mute">These are for other people. They do not block your sign-off.</p>{others}</section>
</main>
<script>
const tabs=document.querySelectorAll('nav button');tabs.forEach(b=>b.onclick=()=>{{tabs.forEach(x=>x.setAttribute('aria-selected',x===b));document.querySelectorAll('main section').forEach(s=>s.hidden=s.id!==b.dataset.t);scrollTo(0,0)}});
document.querySelectorAll('[data-go]').forEach(a=>a.onclick=ev=>{{ev.preventDefault();document.querySelector('nav button[data-t=p]').click();const t=document.getElementById(a.dataset.go);if(t){{t.scrollIntoView({{behavior:'smooth',block:'start'}});t.style.outline='3px solid #D9008D';setTimeout(()=>t.style.outline='',1600)}}}});
const Q={qids},out=document.getElementById('out');
function text(){{const p=Q.map(q=>{{const c=document.querySelector('input[name="'+q+'"]:checked');return c?q+' '+c.value:''}}).filter(Boolean);
const s=document.querySelector('input[name=_sign]:checked'),n=document.getElementById('note').value.trim();
return [s?s.value:'',p.length?p.join(', '):'',n?'Change: '+n:''].filter(Boolean).join('\\n')}}
function upd(){{out.textContent=text()}}document.addEventListener('change',upd);document.getElementById('note').oninput=upd;upd();
document.getElementById('copy').onclick=()=>{{const t=text(),st=document.getElementById('st');navigator.clipboard.writeText(t).then(()=>st.textContent='Copied. Paste it on the review ticket.',()=>{{const r=document.createRange();r.selectNodeContents(out);getSelection().removeAllRanges();getSelection().addRange(r);st.textContent='Selected. Press Cmd+C or Ctrl+C.'}})}};
</script></body></html>'''


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    r = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(sys.argv[1]), "REVIEW_PAGE.html")
    open(out, "w", encoding="utf-8").write(build(r))
    print(f"wrote {out}")
