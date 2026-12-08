#!/usr/bin/env python3
"""Build the review page a designer opens.

Plain words: turns review.json into one self-contained HTML page with five tabs
(Summary, Your decisions, Problems found, Checked by the agent, For other people).
The designer taps their answers and copies one reply to paste on the Linear ticket.

Usage: build_review_page.py <review.json> [out.html]
"""
import html, json, os, re, sys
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


TRIAL = set()


def works_html(r):
    w = r.get("works") or []
    if not w:
        return ""
    return '<div class="works"><h3>What works</h3><ul>' + "".join(f'<li title="How we know: {e(x.get("evidence"))}">{e(x.get("what"))}</li>' for x in w) + "</ul></div>"


def trial_ids():
    import re as _re
    md = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference", "review-checks.md")
    return {m.group(1) for m in (_re.match(r"\|\s*(R[13]-[A-Z]+\d+)\s*\|.*trial\s*\|\s*$", l) for l in open(md, encoding="utf-8")) if m}


def short(t, n=9):
    w = str(t).split()
    return " ".join(w[:n]).rstrip(",.;:") + ("..." if len(w) > n else "")


def clean_label(t):
    return re.sub(r"\s*\(suggested\)", "", str(t or ""))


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


PART_NAMES = {"goal": "The goal", "problem": "The problem", "job:functional": "Job: get it done", "job:emotional": "Job: how they feel",
              "job:social": "Job: how they are seen", "agreed": "An agreed decision", "related": "Another ticket", "quality": "Basic quality"}
STAGE = {"R1": ("Is this the right solution, before it is built?", "You agree the direction. Problems here are cheap to fix: nothing is built yet."),
         "R3": ("Is what was built right, and ready to ship?", "You give the final approval. The direction was agreed at Review 1; this checks the built app keeps it.")}


def part_name(part):
    if part.startswith("step:"):
        return "Solution step " + part[5:]
    return PART_NAMES.get(part, part)


def try_it(f, r):
    url = r.get("prototype_url")
    if not url or (f.get("visual") or {}).get("kind") in (None, "none"):
        return ""
    return f'<p class="try"><a href="{e(url)}" target="_blank" rel="noopener">Try it in the prototype ↗</a></p>'


def matters(f):
    a = f.get("affects") or {}
    if not a.get("part"):
        return ""
    return '<p class="mat"><b>Why it matters: ' + e(part_name(a["part"])) + '.</b> ' + e(a.get("how")) + '</p>'


def project_tab(r, ctx, open_f):
    """The overview a designer reads before any problem, so every concern makes sense."""
    steps = ctx.get("chain_steps") or []
    hits = {}
    for f in open_f:
        p = (f.get("affects") or {}).get("part")
        if p:
            hits.setdefault(p, []).append(f)

    def badge(part):
        fs = hits.get(part, [])
        if not fs:
            return ""
        worst = min(fs, key=lambda f: list(SEV).index(f["severity"]))
        _, fg, bg = SEV[worst["severity"]]
        n = len(fs)
        return f'<a class="hit" href="#{e(fs[0]["id"])}" data-go="{e(fs[0]["id"])}" style="color:{fg};background:{bg}">{n} problem{"s" if n > 1 else ""}</a>'

    d = r.get("diagnosis") or {}
    dn = e(d.get("name"))
    if d.get("link"):
        dn = f'<a href="{e(d["link"])}" target="_blank" rel="noopener">{dn}</a>'
    diag = {
        "attached": f'<div class="diag ok"><b>Judged against the problem diagnosis:</b> {dn}, attached on the ticket.</div>',
        "found_unlabelled": f'<div class="diag warn"><b>Judged against the problem diagnosis:</b> {dn}. It is not attached on the ticket as the problem diagnosis; found in {e(d.get("where"))}. {e(d.get("assigner"))} is asked to attach it.</div>',
        "missing": f'<div class="diag bad"><b>No problem diagnosis was shared.</b> The problem and goal below come from the ticket and brief; the problem checks are "can\'t tell". {e(d.get("assigner"))} is asked to share it.</div>',
    }.get(d.get("status"), "")
    q, sub = STAGE[r["review"]]
    out = [diag, f'<div class="stage"><div class="eyebrow">What this review decides · 1 minute read</div><h2>{e(q)}</h2><p class="mute">{e(sub)}</p></div>']
    if ctx.get("in_short"):
        out.append(f'<p class="inshort">{e(ctx["in_short"])}</p>')
    if ctx.get("terms"):
        out.append('<details class="terms" open><summary>Words used in this review</summary><dl>' + "".join(f'<div><dt>{e(t["term"])}</dt><dd>{e(t["means"])}</dd></div>' for t in ctx["terms"]) + '</dl><p class="mute small">These words are underlined with dots across the page: point at or tap one to see what it means.</p></details>')
    if ctx.get("numbers"):
        out.append('<div class="nums">' + "".join(f'<div class="num1"><b>{e(n["value"])}</b><span>{e(n["label"])}</span></div>' for n in ctx["numbers"]) + "</div>")
    cause = f'<p class="mute small" style="margin-top:8px"><b>Why it happens:</b> {e(ctx.get("cause"))}</p>' if ctx.get("cause") else ""
    out.append('<h2 class="sh">Who it is for, and what is wrong today</h2><div class="grid">'
               f'<div class="card"><h3>The customer</h3><p>{e(ctx.get("customer"))}</p></div>'
               f'<div class="card"><h3>The problem {badge("problem")}</h3><p>{e(ctx.get("problem"))}</p>{cause}</div>'
               f'<div class="card goal"><h3>The goal {badge("goal")}</h3><p>{e(ctx.get("goal"))}</p></div></div>')
    jobs = ctx.get("jobs") or {}
    jl = [("functional", "Get it done", "What they are trying to do"), ("emotional", "How they want to feel", "While doing it"), ("social", "How they want to be seen", "By others")]
    cards = "".join(f'<div class="card job"><h3>{t} {badge("job:" + k)}</h3><p class="mute small">{s2}</p><p>{e(jobs.get(k))}</p></div>' for k, t, s2 in jl if jobs.get(k))
    if cards:
        out.append('<h2 class="sh">Jobs to be done: what the customer is trying to get done</h2><div class="grid">' + cards + "</div>")
    if ctx.get("solution") or steps or ctx.get("chain"):
        out.append('<h2 class="sh">The solution</h2>')
        if ctx.get("solution"):
            out.append(f'<p>{e(ctx["solution"])}</p>')
    if steps:
        cells = []
        for i, st in enumerate(steps, 1):
            weak = st.get("weak")
            if i > 1:
                cells.append(f'<div class="carr{" bad" if weak else ""}" aria-hidden="true">→</div>')
            wk = f'<p class="wk">May not hold: {e(weak)}</p>' if weak else ""
            cells.append(f'<div class="cstep{" weak" if weak else ""}"><div class="cn">{i}</div><p>{e(st.get("step"))}</p>{wk}{badge("step:" + str(i))}</div>')
        out.append('<h3 style="margin-top:14px">How it moves the goal, step by step</h3><div class="chainrow">' + "".join(cells)
                   + '</div><p class="mute small">Red: a link that may not hold. A problem count shows where the review found trouble.</p>')
    elif ctx.get("chain"):
        out.append(f'<div class="card chain"><h3>How the solution moves the goal</h3><p>{e(ctx["chain"])}</p></div>')
    li = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    sc = ctx.get("scope") or {}
    side = []
    if sc.get("in") or sc.get("out"):
        body = (f'<h3>In this review</h3>{li(sc.get("in", []))}' if sc.get("in") else "") + (f'<h3 style="margin-top:10px">Not in it</h3>{li(sc["out"])}' if sc.get("out") else "")
        side.append(f'<div class="card">{body}</div>')
    if ctx.get("agreed"):
        side.append(f'<div class="card"><h3>Already agreed {badge("agreed")}</h3><p class="mute small">The review does not reopen these.</p>{li(ctx["agreed"])}</div>')
    if ctx.get("related"):
        rel = "<ul>" + "".join(f'<li><b>{e(x.get("ref"))}</b> {e(x.get("what"))}</li>' for x in ctx["related"]) + "</ul>"
        side.append(f'<div class="card"><h3>Other tickets that touch this {badge("related")}</h3>{rel}</div>')
    if side:
        out.append('<h2 class="sh">Boundaries</h2><div class="grid">' + "".join(side) + "</div>")
    if hits:
        order = ["problem", "goal", "job:functional", "job:emotional", "job:social"] + [f"step:{i}" for i in range(1, len(steps) + 1)] + ["agreed", "related", "quality"]
        rows = []
        for p in order + [p for p in hits if p not in order]:
            fs = sorted(hits.get(p) or [], key=lambda f: list(SEV).index(f["severity"]))
            if not fs:
                continue
            items = "".join(f'<li><a href="#{e(f["id"])}" data-go="{e(f["id"])}">{chip(*SEV[f["severity"]])} {e(f["affects"].get("how"))}</a></li>' for f in fs)
            rows.append(f'<div class="hitrow"><div class="hp">{e(part_name(p))}</div><ul>{items}</ul></div>')
        out.append('<h2 class="sh">Why the problems in this report matter</h2><p class="mute">Every open problem, by the part of the project it hurts. Tap one to see it.</p>' + "".join(rows))
    out.append('<p style="margin-top:24px"><button class="next" type="button" data-tab="s">Next: the verdict and top problems →</button></p>')
    return "".join(out)


def build(r):
    titles = checks_titles()
    global TRIAL
    TRIAL = trial_ids()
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
{works_html(r)}
{gallery}
<p class="mute small">The customer, the problem, the goal and the jobs are on <a href="#" data-tabl="x">The project</a>.</p>
<details class="srcs"><summary class="mute small">Reviewed: {e(r.get("version"))} · {e(r.get("reviewed_at",""))} · {len(r.get("sources", []))} sources</summary><ul class="small mute">{"".join(f"<li>{e(s.get('name',''))}{(' (' + e(s.get('ref','')) + ')') if s.get('ref') else ''}</li>" for s in r.get("sources", []))}</ul></details>'''

    # Decisions
    qs = []
    for q in r["questions"]:
        rows = "".join(
            f'<tr><th>{lab}</th>' + "".join(f"<td>{e(o.get(key))}</td>" for o in q["options"]) + "</tr>"
            for lab, key in [("Goal", "goal"), ("Customer effort", "customer_effort"), ("Risk", "risk"), ("Team effort", "team_effort")])
        head = "".join(
            f'<th class="{"sug" if o["key"] == q["suggested"] else ""}"><label><input type="radio" name="{e(q["id"])}" value="{e(o["key"])}" {"checked" if o["key"] == q["suggested"] else ""}> {e(o["key"])}. {e(clean_label(o["label"]))}{" <em>(suggested)</em>" if o["key"] == q["suggested"] else ""}</label></th>'
            for o in q["options"])
        about = q.get("about", "")
        qv = P.visual(q.get("visual"), size="s") if q.get("visual") else ""
        qs.append(f'''<div class="q" id="{e(q["id"])}"><div class="qh"><b>{e(q["id"])}</b> {e(q["text"])}</div><div class="qb{' hasv' if qv else ''}">{f'<div class="qv">{qv}</div>' if qv else ''}
<div class="scroll"><table class="opt"><tr><th></th>{head}</tr>{rows}</table></div></div>
<p class="why"><b>Why:</b> {e(q["why"])}</p>{f'<details class="bg"><summary>How we got here</summary><p>{e(q["background"])}</p></details>' if q.get("background") else ''}<p class="mute small">This settles: {e(titles.get(about, "") or about)}{" · for: " + e(q.get("for")) if q.get("for") and q.get("for") != "designer" else ""}</p></div>''')
    reply = f'''<div class="reply"><h3>Your reply</h3><p class="mute">Pick your answers above (the suggested ones are already picked) and make your call on any problem in Problems found. Then copy this and paste it as a comment on the review ticket in Linear, or send it to the agent. Your calls on problems are included.</p>
<label class="ap"><input type="radio" name="_sign" value="Approve" {"checked" if r["verdict"] == "ready_to_sign" else ""}> Approve</label>
<label class="ap"><input type="radio" name="_sign" value="Approve after the High items are fixed" {"checked" if r["verdict"] == "changes_needed" else ""}> Approve after the High items are fixed</label>
<label class="ap"><input type="radio" name="_sign" value="Changes needed" {"checked" if r["verdict"] == "blocked" else ""}> Changes needed</label>
<textarea id="note" placeholder="Anything to change? (optional)"></textarea>
<pre id="out"></pre><button id="copy" type="button">Copy my reply</button> <span id="st" role="status"></span></div>
<div class="dock" id="dock"><span id="dockt"></span><button type="button" id="copy2">Copy my reply</button></div>'''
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
        dv = (f.get("designer_view") or {}).get("view")
        closed = "Fixed" if st == "fixed" else {"accept": "Won't fix", "reject": "Not a problem"}.get(dv, "Accepted")
        state = "" if st == "open" else f'<span class="chip" style="color:#00804A;background:#E3F6EC">{closed}</span> '
        more = f'''<details class="more"><summary>Evidence and detail</summary><dl>{f'<dt>Detail</dt><dd>{e(f["detail"])}</dd>' if f.get("detail") else ''}
<dt>Rule</dt><dd>{e(f.get("rule") or titles.get(f["check"], ""))}</dd><dt>Where</dt><dd>{e(", ".join(f.get("where") or []))}</dd>
<dt>Evidence</dt><dd>{e(" · ".join(f.get("evidence") or []))}</dd>{f'<dt>Fixed by</dt><dd>{e(f["fixed_by"])}</dd>' if f.get("fixed_by") else ''}{f'<dt>Accepted by</dt><dd>{e(f["accepted_by"])}</dd>' if f.get("accepted_by") else ''}<dt>How sure</dt><dd>{e(f.get("sure"))}%</dd></dl></details>'''
        call = ""
        if st == "open" and f["decider"] != "other":
            nm = e(f["id"])
            call = (f'<div class="call" data-fid="{nm}" data-what="{e(short(f["what"]))}"><span class="cl">Your call</span>'
                    + "".join(f'<label><input type="radio" name="call-{nm}" value="{v}"> {t}</label>' for v, t in (("Fix it", "Fix it"), ("Won't fix", "Won't fix"), ("Not a problem", "Not a problem")))
                    + f'<textarea class="cw" rows="2" hidden placeholder="Why? One line, saved with the review. For example: for the customer, the engineer and Wiom are the same."></textarea></div>')
        elif st == "accepted" and f.get("accepted_by"):
            call = f'<p class="said"><b>Decided:</b> {e(f["accepted_by"])}</p>'
        kind = "fixed" if st != "open" else f["decider"]
        fl.append(f'''<article data-k="{kind}" class="pc{' done' if st != 'open' else ''}{' other' if f['decider']=='other' else ''}{' wide' if (f.get('visual') or {}).get('kind')=='flow' else ''}" id="{e(f["id"])}">
<div class="pv">{vis or '<div class="novis">No screen shows this: it is about the plan, not a screen.</div>'}</div>
<div class="pt"><div class="ph1">{state}{chip(sl, sf, sb)} <span class="mute small">{e(dec)} · {e(f["id"])}{" · fix " + e(f["due"]) if f.get("due") and st == "open" else ""}{" · confirmed " + e(f["confirms"]) if f.get("confirms") else ""}</span>{' <span class="chip" style="color:#4B2BB3;background:#ECE7FF">New check</span>' if f.get("check") in TRIAL else ""}<label class="seen"><input type="checkbox" data-seen="{e(f["id"])}"> Looked at</label></div>
<h3 class="pw">{e(f["what"])}</h3>{matters(f)}<p class="py">{e(f["why"])}</p>{try_it(f, r)}{f'<p class="pf"><b>Fix:</b> {e(f["suggestion"])}</p>' if f.get("suggestion") else ''}{call}{more}</div></article>''')
    kinds = [("all", "All", len(fl)), ("designer", "You decide", sum(1 for f in open_f if f["decider"] == "designer")),
             ("agent", "Agent checked", sum(1 for f in open_f if f["decider"] == "agent")), ("other", "For others", n_other),
             ("fixed", "Closed", sum(1 for f in r["findings"] if f.get("status") in ("fixed", "accepted")))]
    bar = '<div class="fbar">' + "".join(f'<button type="button" class="fb" data-f="{k}" aria-pressed="{str(k == "all").lower()}">{t} ({n})</button>' for k, t, n in kinds if n or k == "all") + f'<span class="prog" id="prog"></span></div>'
    problems = (bar + "".join(fl)) if fl else '<p class="mute">No problems found.</p>'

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
    terms_js = json.dumps([{"term": t["term"], "means": t["means"]} for t in ctx.get("terms") or []], ensure_ascii=False).replace("</", "<\\/")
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
.works{{background:#E3F6EC;border-radius:14px;padding:12px 16px;margin:0 0 6px}}.works h3{{color:#00804A}}.works ul{{margin:0;padding-left:18px}}
.qb.hasv{{display:grid;grid-template-columns:auto minmax(0,1fr);gap:16px;align-items:start}}@media(max-width:760px){{.qb.hasv{{grid-template-columns:minmax(0,1fr)}}}}
.srcs{{margin-top:14px}}.srcs summary{{cursor:pointer}}.srcs ul{{margin:6px 0 0;padding-left:18px}}
.fbar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:14px;position:sticky;top:52px;background:#fff;padding:8px 0;z-index:2}}.fb{{font:inherit;font-size:14px;border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 12px;cursor:pointer;min-height:36px}}.fb[aria-pressed=true]{{background:var(--ink);color:#fff;border-color:var(--ink)}}.prog{{margin-left:auto;font-size:13px;color:var(--mute);font-weight:600}}
.seen{{float:right;font-size:13px;color:var(--mute);cursor:pointer;display:inline-flex;gap:6px;align-items:center;min-height:32px}}article.seen1{{opacity:.55}}
.dock{{display:none;position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid var(--line);padding:10px max(4vw,16px);gap:12px;align-items:center;justify-content:space-between;z-index:4;box-shadow:0 -4px 14px rgba(22,16,33,.08)}}body.ond .dock{{display:flex}}#dockt{{font-size:14px;color:var(--mute);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}}#copy2{{flex:none;font:inherit;font-weight:700;border:0;border-radius:12px;padding:10px 18px;background:var(--pink);color:#fff;cursor:pointer;min-height:44px}}body.ond main{{padding-bottom:110px}}
.pt{{min-width:0}}.pw,.py,.pf{{overflow-wrap:anywhere}}

.diag{{border-radius:12px;padding:10px 14px;margin-bottom:12px;font-size:14px}}.diag.ok{{background:#E3F6EC}}.diag.warn{{background:#FEF6D8}}.diag.bad{{background:#FDE7EA}}.diag a{{color:inherit}}
.stage{{background:var(--lav);border-radius:16px;padding:16px 20px}}.stage h2{{margin:4px 0;font-size:22px}}.stage p{{margin:0}}
.inshort{{font-size:19px;line-height:1.5;margin:20px 0}}
.nums{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}}.num1{{border:1px solid var(--line);border-radius:14px;padding:14px 16px}}.num1 b{{display:block;font-size:30px;color:var(--pink);line-height:1.1}}.num1 span{{font-size:14px;color:var(--mute)}}
.card.goal{{border-left:4px solid #00804A}}.card.job{{border-top:4px solid var(--pink)}}
.hit{{display:inline-block;font-size:12px;font-weight:700;padding:1px 8px;border-radius:999px;text-decoration:none;margin-left:6px;vertical-align:middle}}
.chainrow{{display:flex;align-items:stretch;gap:6px;overflow-x:auto;padding:6px 2px 10px}}
.cstep{{flex:1 1 0;min-width:130px;border:1px solid var(--line);border-radius:14px;padding:12px;background:#fff}}.cstep p{{margin:6px 0 0;font-size:14px}}.cstep .cn{{width:26px;height:26px;border-radius:50%;background:var(--ink);color:#fff;display:grid;place-items:center;font-weight:800;font-size:13px}}
.cstep.weak{{border:2px dashed #E5004B;background:#FFF5F8}}.cstep .wk{{color:#B00020;font-weight:600;font-size:13px}}.cstep .hit{{margin:8px 0 0}}
.carr{{flex:none;align-self:center;font-size:22px;color:#7a6a92}}.carr.bad{{color:#E5004B}}
.hitrow{{display:grid;grid-template-columns:180px 1fr;gap:12px;border-top:1px solid var(--line);padding:10px 0}}.hp{{font-weight:700}}.hitrow ul{{margin:0;padding:0;list-style:none}}.hitrow li{{margin:0 0 6px}}.hitrow a{{color:inherit;text-decoration:none}}.hitrow a:hover{{color:var(--pink)}}
@media(max-width:560px){{.hitrow{{grid-template-columns:1fr}}}}
.next{{font:inherit;font-weight:700;border:0;border-radius:12px;padding:12px 22px;background:var(--pink);color:#fff;cursor:pointer;min-height:48px}}
.try{{margin:0 0 8px;font-size:14px}}.try a{{color:var(--pink);font-weight:700}}
.call{{margin:10px 0 4px;padding:10px 12px;border:1px dashed var(--line);border-radius:10px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;font-size:14px}}.call .cl{{font-weight:800}}.call label{{cursor:pointer;display:inline-flex;gap:6px;align-items:center;min-height:32px}}.call textarea{{flex-basis:100%;margin:4px 0 0;min-height:44px}}.call.need textarea{{border-color:#E5004B}}.said{{font-size:14px;margin:8px 0 0;background:#E3F6EC;border-radius:8px;padding:6px 10px}}
details.terms{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:14px 0}}details.terms summary{{font-weight:800;cursor:pointer}}details.terms dl{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px 18px;margin:10px 0 6px}}details.terms dt{{font-weight:700}}details.terms dd{{margin:0;color:var(--mute);font-size:14px}}
.tm{{text-decoration:underline dotted #7a6a92;text-underline-offset:3px;cursor:help;position:relative}}.tm.on::after{{content:attr(data-m);position:absolute;left:0;top:1.6em;z-index:5;width:max-content;max-width:260px;background:#161021;color:#fff;font-size:13px;font-weight:400;line-height:1.4;padding:6px 10px;border-radius:8px;white-space:normal}}
details.bg{{margin:4px 0 0;font-size:14px;color:var(--mute)}}details.bg summary{{cursor:pointer}}details.bg p{{margin:4px 0 0}}
.mat{{margin:0 0 8px;font-size:14px;background:var(--lav);border-radius:8px;padding:6px 10px}}

@media(max-width:760px){{.pc{{grid-template-columns:minmax(0,1fr)}}}}
{VCSS}{P.style()}.ck td{{border-top:1px solid var(--line);padding:9px 8px;vertical-align:top;font-size:14px}}.ck td:first-child{{width:110px}}
</style></head><body>
<header><div class="eyebrow">Design review · {e(rev_name)}</div><h1>{e(r["title"])}</h1><p class="mute">{e(r["app"])} · {e(r["version"])}{f' · <a href="{e(r["prototype_url"])}" target="_blank" rel="noopener">Open the prototype ↗</a>' if r.get("prototype_url") else ""}</p></header>
<nav><div role="tablist">
<button role="tab" aria-selected="true" data-t="x">1. The project</button><button role="tab" data-t="s">2. Summary</button><button role="tab" data-t="d">3. Your decisions ({len(r["questions"])})</button>
<button role="tab" data-t="p">4. Problems found ({len(open_f)})</button><button role="tab" data-t="c">Checked by the agent ({len(passed)})</button><button role="tab" data-t="o">For other people ({len(r.get("for_others", []))})</button></div></nav>
<main>
<section id="x">{project_tab(r, ctx, open_f)}</section><section id="s" hidden>{summary}</section><section id="d" hidden>{decisions}</section><section id="p" hidden>{problems}</section>
<section id="c" hidden><p class="mute">Every check, its result and its evidence. Passed checks were measured by the agent; you do not need to redo them.</p>{checks}</section>
<section id="o" hidden><p class="mute">These are for other people. They do not block your sign-off.</p>{others}</section>
</main>
<script>
const tabs=document.querySelectorAll('nav button');tabs.forEach(b=>b.onclick=()=>{{tabs.forEach(x=>x.setAttribute('aria-selected',x===b));document.body.classList.toggle('ond',b.dataset.t==='d'||b.dataset.t==='p');document.querySelectorAll('main section').forEach(s=>s.hidden=s.id!==b.dataset.t);scrollTo(0,0)}});
{{const m=location.hash.match(/^#t=(\w)/);if(m){{const b=document.querySelector('nav button[data-t='+m[1]+']');if(b)setTimeout(()=>b.click(),0)}}}}
document.querySelectorAll('[data-tab],[data-tabl]').forEach(b=>b.onclick=ev=>{{ev.preventDefault();document.querySelector('nav button[data-t='+(b.dataset.tab||b.dataset.tabl)+']').click()}});
document.querySelectorAll('[data-go]').forEach(a=>a.onclick=ev=>{{ev.preventDefault();document.querySelector('nav button[data-t=p]').click();const t=document.getElementById(a.dataset.go);if(t){{t.scrollIntoView({{behavior:'smooth',block:'start'}});t.style.outline='3px solid #D9008D';setTimeout(()=>t.style.outline='',1600)}}}});
document.querySelectorAll('.fb').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.fb').forEach(x=>x.setAttribute('aria-pressed',x===b));const k=b.dataset.f;document.querySelectorAll('article.pc').forEach(a=>a.hidden=!(k==='all'||a.dataset.k===k))}});
const SK='dr-seen-'+location.pathname+document.title;let seen={{}};try{{seen=JSON.parse(localStorage.getItem(SK)||'{{}}')}}catch(x){{}}
function prog(){{const all=document.querySelectorAll('[data-seen]'),n=[...all].filter(c=>c.checked).length;const p=document.getElementById('prog');if(p)p.textContent=n+' of '+all.length+' looked at'}}
document.querySelectorAll('[data-seen]').forEach(c=>{{c.checked=!!seen[c.dataset.seen];c.closest('article').classList.toggle('seen1',c.checked);c.onchange=()=>{{seen[c.dataset.seen]=c.checked;c.closest('article').classList.toggle('seen1',c.checked);try{{localStorage.setItem(SK,JSON.stringify(seen))}}catch(x){{}}prog()}}}});prog();
const TERMS={terms_js};
(function(){{const V=[];TERMS.forEach(t=>{{const m=t.term.match(/^(.*?)\s*\((.*)\)$/);(m?[m[1],m[2]]:[t.term]).forEach(w=>V.push([w,t.means]))}});if(!V.length)return;
V.sort((a,b)=>b[0].length-a[0].length);const esc=w=>w.replace(/[.*+?^${{}}()|[\\]\\\\]/g,'\\\\$&');const RE=new RegExp('\\\\b('+V.map(v=>esc(v[0])).join('|')+')s?\\\\b','gi');
const mean=w=>{{const l=w.toLowerCase();const v=V.find(v=>l===v[0].toLowerCase()||l===v[0].toLowerCase()+'s');return v?v[1]:''}};
const W=document.createTreeWalker(document.querySelector('main'),NodeFilter.SHOW_TEXT,{{acceptNode:n=>n.parentElement.closest('details.terms,pre,textarea,script,style,label,abbr,.tm,button,h2')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}});
const N=[],SEEN=new WeakMap();while(W.nextNode())N.push(W.currentNode);N.forEach(n=>{{const t=n.nodeValue;RE.lastIndex=0;if(!RE.test(t))return;const box=n.parentElement.closest('article,.q,.card,.verdict,.stage,.sum,.hitrow,section');if(!SEEN.has(box))SEEN.set(box,new Set());const sn=SEEN.get(box);const f=document.createDocumentFragment();let i=0;t.replace(RE,(m,_,o)=>{{const k=mean(m);if(sn.has(k))return m;sn.add(k);f.append(t.slice(i,o));const a=document.createElement('span');a.className='tm';a.tabIndex=0;a.dataset.m=mean(m);a.title=a.dataset.m;a.textContent=m;f.append(a);i=o+m.length}});f.append(t.slice(i));n.replaceWith(f)}});
document.addEventListener('click',ev=>{{const x=ev.target.closest('.tm');document.querySelectorAll('.tm.on').forEach(y=>{{if(y!==x)y.classList.remove('on')}});if(x)x.classList.toggle('on')}})}})();
const CK='dr-call-'+location.pathname+document.title;let calls={{}};try{{calls=JSON.parse(localStorage.getItem(CK)||'{{}}')}}catch(x){{}}
function saveCalls(){{try{{localStorage.setItem(CK,JSON.stringify(calls))}}catch(x){{}}}}
document.querySelectorAll('.call').forEach(d=>{{const id=d.dataset.fid,ta=d.querySelector('textarea'),c=calls[id]||{{}};
if(c.v){{const i=d.querySelector('input[value="'+c.v+'"]');if(i)i.checked=true}}ta.value=c.w||'';ta.hidden=!c.v||c.v==='Fix it';
d.querySelectorAll('input').forEach(i=>i.addEventListener('change',()=>{{calls[id]={{v:i.value,w:ta.value}};ta.hidden=i.value==='Fix it';if(!ta.hidden)ta.focus();saveCalls();upd()}}));
ta.oninput=()=>{{calls[id]=Object.assign(calls[id]||{{}},{{w:ta.value}});saveCalls();upd()}}}});
function callLines(){{const L=[];document.querySelectorAll('.call').forEach(d=>{{const c=calls[d.dataset.fid];if(!c||!c.v)return;const w=(c.w||'').trim().replace(/\s+/g,' ');
const need=c.v!=='Fix it'&&w.split(' ').length<3;d.classList.toggle('need',need);L.push(d.dataset.fid+' '+c.v+' ('+d.dataset.what+')'+(c.v==='Fix it'?'':': '+(need?'[reason needed]':w)))}});return L}}
const Q={qids},out=document.getElementById('out');
function text(){{const p=Q.map(q=>{{const c=document.querySelector('input[name="'+q+'"]:checked');return c?q+' '+c.value:''}}).filter(Boolean);
const s=document.querySelector('input[name=_sign]:checked'),n=document.getElementById('note').value.trim();
return [s?s.value:'',p.length?p.join(', '):'',...callLines(),n?'Change: '+n:''].filter(Boolean).join('\\n')}}
function upd(){{const t=text();out.textContent=t;const d=document.getElementById('dockt');if(d)d.textContent=t.replace(/\\n/g,' · ')}}document.addEventListener('change',upd);document.getElementById('note').oninput=upd;upd();
document.getElementById('copy2').onclick=()=>document.getElementById('copy').click();
function say(x){{document.getElementById('st').textContent=x;const d=document.getElementById('dockt');if(d){{d.textContent=x;setTimeout(upd,3500)}}}}
document.getElementById('copy').onclick=()=>{{const t=text();if(t.includes('[reason needed]')){{say('Add a reason to each Won\\'t fix or Not a problem first.');return}}navigator.clipboard.writeText(t).then(()=>say('Copied. Paste it as a comment on the review ticket.'),()=>{{const r=document.createRange();r.selectNodeContents(out);getSelection().removeAllRanges();getSelection().addRange(r);say('Selected. Press Cmd+C or Ctrl+C.')}})}};
</script></body></html>'''


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    r = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(sys.argv[1]), "REVIEW_PAGE.html")
    open(out, "w", encoding="utf-8").write(build(r))
    print(f"wrote {out}")
