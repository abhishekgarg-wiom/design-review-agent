#!/usr/bin/env python3
"""Design Review Agent checker.

Plain words: this script keeps every review honest. It checks the review data
(review.json), merges the reviewers' work, works out the verdict by rule, and
checks that every message to a person is short and asks clear questions.

Usage:
  drcheck.py checks [R1|R3]              list the check ids and who decides each
  drcheck.py merge <review-folder>       merge lanes/*.json into review.json, set the verdict
  drcheck.py review <review.json>        validate a review (must pass before showing anyone)
  drcheck.py tidy <review.json>          after the verifier: renumber questions, mark the first message's (at most 5)
  drcheck.py message [--chat|--ticket|--note] <MSG_file.md>   validate a message (chat to the person: default;
                                         ticket: the ticket comment; note: a draft for another person)
  drcheck.py answer <review.json> <Qid> <letter> "<who, when, words>"   record a designer's answer
  drcheck.py judge <review.json> <Fid> agree|accept|reject "<who, when>" ["why"]   record the designer's view of a finding
  drcheck.py reply <review.json> <reply.txt> "<who>"   record a designer's whole reply from the review page
                                         (sign-off, Q answers, per-problem calls), then add it to calibration
  drcheck.py owners <review.json> [out.md]   one ticket comment for the owners: the items the designer chose to send
  drcheck.py learn <review.json> [calibration.jsonl]   add the designer's answers and views to the calibration records
  drcheck.py stats [calibration.jsonl]   how often designers agree, per check; which trial checks can leave trial
"""
import json, re, sys, os, glob

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS_MD = os.path.join(HERE, "..", "reference", "review-checks.md")

SEVERITIES = ["blocker", "high", "medium", "nit"]
RESULTS = ["pass", "fail", "cannot_tell", "for_designer"]
DECIDERS = ["agent", "designer", "other"]
POINTS = ["goal", "customer_effort", "risk", "team_effort"]
JARGON = [r"\bPRD-\d", r"\bDD-\d", r"\bCC-\d", r"\bgate\b", r"\bW·V\b", r"\bL·F\b", r"\bE12\b", r"\bS4b\b",
          r"\bsha\b", r"\bjson\b", r"\blane\b", r"\btrace row\b", r"\bfixture\b"]
MAX_MSG_WORDS = 180
MAX_QUESTIONS_IN_MSG = 5


def load_checks():
    """Read the check table from review-checks.md: id -> set of deciders."""
    out = {}
    for line in open(CHECKS_MD, encoding="utf-8"):
        m = re.match(r"\|\s*(R[13]-[A-Z]+\d+)\s*\|(.*)\|\s*(.+?)\s*\|\s*$", line)
        if not m:
            continue
        who = m.group(3).lower()
        ds = set()
        if "agent" in who:
            ds.add("agent")
        if "designer" in who:
            ds.add("designer")
        out[m.group(1)] = ds
        if "trial" in who:
            TRIAL.add(m.group(1))
    return out


TRIAL = set()


def fail(errs):
    for e in errs:
        print("FAIL:", e)
    print(f"{len(errs)} problem(s). Fix them and run again.")
    sys.exit(1)


def verdict_for(findings):
    # Items for other people (decider "other") never block the designer's sign-off.
    open_ = [f for f in findings if f.get("status", "open") == "open" and f.get("decider") != "other"]
    if any(f.get("severity") == "blocker" for f in open_):
        return "blocked"
    if any(f.get("severity") == "high" for f in open_):
        return "changes_needed"
    return "ready_to_sign"


def plain_problems(text, where):
    errs = []
    if "—" in text:
        errs.append(f"{where}: has an em dash; use a colon, comma or full stop")
    for pat in JARGON:
        if re.search(pat, text, re.I):
            errs.append(f"{where}: system word or code ({pat.strip(chr(92)+'b')}); say it in plain words")
    return errs


# Words a designer new to the project may not know: each one used on the page must be in context.terms
INSIDER = [r"\bOTP\b", r"\bdp\b", r"\bguardrails?\b", r"\blapsed\b", r"\bhandshake\b", r"\bcarry fee\b",
           r"\bcatalogue\b", r"\bpersona\b", r"\bpro-rata\b", r"\bdevice-only\b", r"\bmoney customers?\b", r"\bphoto route\b"]
# Where things came from (files, lines, times) belong in background or evidence, not in the question itself
SOURCE_REF = re.compile(r"\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b|\b\w+\.(md|json|html)\b|\bline \d+|\b\d{1,2}:\d{2}\b|accepted all suggestions")
Q_LIMITS = {"text": 28, "why": 30, "background": 45}


def check_readable(r):
    """A designer should grab each part in one read: short questions, short options, every insider word explained."""
    errs = []
    ctx = r.get("context") or {}
    terms = ctx.get("terms") or []
    if not 3 <= len(terms) <= 12:
        errs.append(f"context.terms has {len(terms)} entries; list 3 to 12 words a newcomer may not know, each with what it means")
    known = " ".join(str(t.get("term", "")) for t in terms)
    for t in terms:
        if not str(t.get("term", "")).strip() or not str(t.get("means", "")).strip():
            errs.append("context.terms: each needs term and means")
        elif words(t["means"]) > 15:
            errs.append(f"context.terms '{t['term']}': means is {words(t['means'])} words; at most 15")
    for k in ("customer", "problem", "cause", "goal"):
        if words(ctx.get(k)) > 45:
            errs.append(f"context.{k} is {words(ctx.get(k))} words; at most 45 (numbers go in context.numbers)")
    d = r.get("diagnosis") or {}
    if words(d.get("where")) > 15 or re.search(r"\.(html|md|pdf)\b|_", str(d.get("name", ""))):
        errs.append("diagnosis: give name as a plain title (no file name) and where in at most 15 words")
    n_other = sum(1 for f in r.get("findings", []) if f.get("status", "open") == "open" and f.get("decider") == "other")
    m = re.search(r"\b(\d+) (items?|problems?)[^.]*(PM|others|other people|not block)", r.get("summary", ""))
    if m and int(m.group(1)) != n_other:
        errs.append(f"summary says {m.group(1)} items for others, but {n_other} open problems are for other people; the page counts must match")
    if words(r.get("summary")) > 50:
        errs.append(f"summary is {words(r.get('summary'))} words; at most 50: the verdict, the one or two things that matter, what is not yours")
    for q in r.get("questions", []):
        qid = q.get("id", "?")
        for k, lim in Q_LIMITS.items():
            if words(q.get(k)) > lim:
                errs.append(f"question {qid}: {k} is {words(q.get(k))} words; at most {lim} (history goes in background)")
        if str(q.get("text", "")).count("?") != 1:
            errs.append(f"question {qid}: ask one thing (one question mark)")
        if SOURCE_REF.search(str(q.get("text", ""))):
            errs.append(f"question {qid}: file names, line numbers or times are in the question; move them to background")
        for o in q.get("options", []):
            if words(o.get("label")) > 12:
                errs.append(f"question {qid} option {o.get('key')}: label is {words(o.get('label'))} words; at most 12")
            for p in POINTS:
                if words(o.get(p)) > 18:
                    errs.append(f"question {qid} option {o.get('key')}: {p} is {words(o.get(p))} words; at most 18")
    seen = " ".join([r.get("summary", ""), ctx.get("in_short", ""), ctx.get("solution", "")]
                    + [f"{f.get('what','')} {f.get('why','')} {f.get('suggestion','')}" for f in r.get("findings", []) if f.get("status", "open") == "open"]
                    + [q.get("text", "") + " " + " ".join(str(o.get(p, "")) for o in q.get("options", []) for p in POINTS + ["label"]) for q in r.get("questions", [])])
    for pat in INSIDER:
        m = re.search(pat, seen, re.I)
        if m and not re.search(pat, known, re.I):
            errs.append(f"'{m.group(0)}' is used but not explained: add it to context.terms")
    return errs


VISUAL_AREAS = re.compile(r"^R[13]-(J|G|U|W|V|C)\d|^R1-S4$")
WORD_LIMITS = {"what": 20, "why": 20, "suggestion": 15}


def wide_image(path):
    try:
        from PIL import Image
        w, h = Image.open(path).size
        return w > h
    except Exception:
        return False


def check_visual(v, where, scr):
    errs = []
    kind = v.get("kind")
    if kind not in ("screen", "flow", "none", "sketch"):
        return [f"{where}: visual.kind must be screen, flow, sketch or none"]
    if kind == "sketch":
        sc = v.get("screens") or []
        if not 1 <= len(sc) <= 3:
            errs.append(f"{where}: a sketch shows 1 to 3 small screens")
        for x in sc:
            if not x.get("rows"):
                errs.append(f"{where}: each sketch screen needs rows (what is on it)")
        return errs
    if kind == "none":
        if not str(v.get("why", "")).strip():
            errs.append(f"{where}: visual is none, so say why no screen can show it")
        return errs
    items = v.get("shots", []) if kind == "screen" else v.get("flow", [])
    if kind == "screen" and not 1 <= len(items) <= 3:
        errs.append(f"{where}: a screen visual shows 1 to 3 screens")
    if kind == "flow" and not 3 <= len(items) <= 7:
        errs.append(f"{where}: a flow visual shows 3 to 7 steps in order")
    if kind == "flow" and not any(i.get("broken") or "missing" in i for i in items):
        errs.append(f"{where}: a flow visual must mark the broken or missing step")
    for i in items + ([v["fix_shot"]] if v.get("fix_shot") else []):
        if "missing" in i:
            continue
        sid = i.get("screen")
        if scr is not None and not scr.has(sid):
            errs.append(f"{where}: screen '{sid}' not found in the review's screen folders")
            continue
        if scr is not None and wide_image(scr.get(sid)["png"]):
            errs.append(f"{where}: screen '{sid}' is a wide page screenshot; use the single phone screen, it shows the spot at a readable size")
        mk = i.get("mark") or {}
        if mk.get("text") and scr is not None and scr.find_text(sid, mk["text"]) is None and not scr.get(sid).get("xml") is None:
            errs.append(f"{where}: the words '{mk['text']}' are not on screen '{sid}'; copy them exactly, or give a box")
    return errs


def words(x):
    return len(str(x or "").split())


def check_diagnosis(r):
    """The review must say what problem diagnosis it was judged against, and ask the assigner when it is not properly on the ticket."""
    d = r.get("diagnosis") or {}
    st = d.get("status")
    if st not in ("attached", "found_unlabelled", "missing"):
        return ["diagnosis.status must be attached, found_unlabelled or missing (SKILL.md Step 1b)"]
    errs = []
    if st != "missing" and not (str(d.get("name", "")).strip() and str(d.get("where", "")).strip()):
        errs.append("diagnosis: give its name and where it was found")
    if st != "attached":
        who = str(d.get("assigner", "")).strip()
        if not who:
            errs.append("diagnosis is not attached on the ticket: name the assigner to ask")
        elif not any(who.lower() in str(o.get("to", "")).lower() for o in r.get("for_others", [])):
            errs.append(f"diagnosis is not attached on the ticket: add a for_others note to {who} asking to attach it")
    return errs


def check_overview(ctx):
    """The project tab: a designer who has never seen the project must understand it before the problems."""
    errs = []
    for k, lim in (("in_short", 40), ("solution", 60)):
        if not str(ctx.get(k, "")).strip():
            errs.append(f"context.{k} is empty: the designer reads the project overview first")
        elif words(ctx[k]) > lim:
            errs.append(f"context.{k} is {words(ctx[k])} words; at most {lim}")
    if not str((ctx.get("jobs") or {}).get("functional", "")).strip():
        errs.append("context.jobs.functional is empty: say the customer's main job")
    steps = ctx.get("chain_steps") or []
    if not 3 <= len(steps) <= 7:
        errs.append(f"context.chain_steps has {len(steps)} steps; write the solution as 3 to 7 steps")
    for i, st in enumerate(steps, 1):
        if not str(st.get("step", "")).strip():
            errs.append(f"context.chain_steps {i} is empty")
        elif words(st["step"]) > 12:
            errs.append(f"context.chain_steps {i} is {words(st['step'])} words; at most 12")
        if words(st.get("weak")) > 15:
            errs.append(f"context.chain_steps {i}: weak is {words(st.get('weak'))} words; at most 15")
    nums = ctx.get("numbers") or []
    if len(nums) > 4 or any(not str(n.get("value", "")).strip() or not str(n.get("label", "")).strip() for n in nums):
        errs.append("context.numbers: at most 4, each with value and label")
    for k in ("in_short", "solution"):
        errs += plain_problems(str(ctx.get(k, "")), f"context.{k}")
    return errs


AFFECT_PARTS = re.compile(r"^(goal|problem|job:(functional|emotional|social)|step:\d+|agreed|related|quality)$")


def check_affects(f, ctx):
    fid = f.get("id", "?")
    a = f.get("affects") or {}
    part = str(a.get("part", ""))
    if not part or not str(a.get("how", "")).strip():
        return [f"finding {fid}: say which part of the project it hurts and how (affects); the verifier sets it"]
    errs = []
    if not AFFECT_PARTS.match(part):
        errs.append(f"finding {fid}: affects.part '{part}' must be goal, problem, job:functional|emotional|social, step:<n>, agreed, related or quality")
    elif part.startswith("step:") and not 1 <= int(part[5:]) <= len(ctx.get("chain_steps") or []):
        errs.append(f"finding {fid}: affects.part {part} is not a step in context.chain_steps")
    if words(a.get("how")) > 15:
        errs.append(f"finding {fid}: affects.how is {words(a.get('how'))} words; at most 15")
    return errs


def validate(r):
    errs = []
    scr = None
    if r.get("screens"):
        sys.path.insert(0, HERE)
        from screens import Screens
        scr = Screens(r["screens"])
    checks = load_checks()
    rev = r.get("review")
    if rev not in ("R1", "R3"):
        errs.append('review must be "R1" or "R3"')
    for k in ["title", "app", "version", "context", "checks", "findings", "questions", "verdict", "summary"]:
        if k not in r:
            errs.append(f"missing field: {k}")
    if errs:
        return errs
    ctx = r["context"]
    for k in ["customer", "problem", "goal"]:
        if not str(ctx.get(k, "")).strip():
            errs.append(f"context.{k} is empty: the review must start from the customer, the problem and the goal")
    errs += check_overview(ctx)
    errs += check_diagnosis(r)
    works = r.get("works") or []
    if not 1 <= len(works) <= 3 or any(not str(w.get("what", "")).strip() or not str(w.get("evidence", "")).strip() for w in works):
        errs.append("works: say 1 to 3 things that work well, each with evidence (NN/g design critique: start with what works)")
    for w in works:
        if words(w.get("what")) > 15:
            errs.append(f"works: '{str(w.get('what'))[:40]}...' is over 15 words")

    fids = {f.get("id") for f in r["findings"]}
    qs = {q.get("id"): q for q in r["questions"]}
    answered = {q.get("about") for q in r["questions"] if str(q.get("answer", "")).strip()}
    seen = set()
    for c in r["checks"]:
        cid = c.get("id")
        if cid in seen:
            errs.append(f"check {cid} appears twice")
        seen.add(cid)
        if cid not in checks or not cid.startswith(rev + "-"):
            errs.append(f"check {cid} is not a {rev} check in review-checks.md")
            continue
        res = c.get("result")
        if res not in RESULTS:
            errs.append(f"check {cid}: result must be one of {RESULTS}")
        if c.get("decider") not in checks[cid]:
            errs.append(f"check {cid}: decider '{c.get('decider')}' does not match review-checks.md ({'/'.join(sorted(checks[cid]))})")
        if res == "pass" and c.get("decider") == "designer" and cid not in answered:
            errs.append(f"check {cid} is a designer check: the agent cannot pass it; mark it for_designer and ask a question")
        if res == "pass" and not c.get("evidence"):
            errs.append(f"check {cid} passed with no evidence")
        if res == "fail" and not c.get("findings"):
            errs.append(f"check {cid} failed but raises no finding")
        for f in c.get("findings", []):
            if f not in fids:
                errs.append(f"check {cid} points to unknown finding {f}")
        if res == "cannot_tell" and not str(c.get("note", "")).strip():
            errs.append(f"check {cid} is cannot_tell: say in note what would settle it")
        if res == "for_designer" and not any(q.get("about") == cid for q in r["questions"]) and not c.get("findings"):
            errs.append(f"check {cid} is for the designer but no question is about it")
    missing = [cid for cid in checks if cid.startswith(rev + "-") and cid not in seen]
    if missing:
        errs.append(f"checks not run: {', '.join(missing)} (every check must have a result, even cannot_tell)")

    for f in r["findings"]:
        fid = f.get("id", "?")
        for k in ["what", "why", "evidence", "severity", "sure", "check", "decider"]:
            if f.get(k) in (None, "", []):
                errs.append(f"finding {fid}: missing {k}")
        if f.get("check") in TRIAL and f.get("severity") == "blocker":
            errs.append(f"finding {fid}: {f.get('check')} is a trial check, so it cannot raise a Blocker yet; use High")
        if f.get("severity") not in SEVERITIES:
            errs.append(f"finding {fid}: severity must be one of {SEVERITIES}")
        if f.get("decider") not in DECIDERS:
            errs.append(f"finding {fid}: decider must be one of {DECIDERS}")
        if f.get("decider") == "other" and not str(f.get("owner", "")).strip():
            errs.append(f"finding {fid}: decider is other, so name the owner")
        if f.get("check") not in checks:
            errs.append(f"finding {fid}: unknown check {f.get('check')}")
        st = f.get("status", "open")
        if st not in ("open", "fixed", "accepted", "dropped"):
            errs.append(f"finding {fid}: status must be open, fixed, accepted or dropped")
        if st == "fixed" and not str(f.get("fixed_by", "")).strip():
            errs.append(f"finding {fid}: fixed, so say by what in fixed_by (a later version, a decision with its date)")
        if st == "dropped" and not re.match(r"^(not true:|same as F\d+|no effect on the customer or goal:|not sure enough:|matches past designer rejections:)", str(f.get("dropped_why", "")).strip()):
            errs.append(f"finding {fid}: dropped_why must start with 'not true:', 'same as F<n>', 'no effect on the customer or goal:', 'not sure enough:' or 'matches past designer rejections:'; a real problem settled later is fixed or accepted, never dropped")
        if st == "accepted" and not str(f.get("accepted_by", "")).strip():
            errs.append(f"finding {fid}: accepted, so say who accepted it, when, in accepted_by")
        if st == "open" and f.get("severity") in ("high", "blocker") and f.get("decider") != "other":
            try:
                yes, of = map(int, str(f.get("confirms", "")).split("/"))
            except ValueError:
                yes, of = 0, 0
            if of < 3 or yes < 2:
                errs.append(f"finding {fid}: a {f.get('severity')} must be confirmed by at least 2 of 3 independent checks (confirms: \"2/3\"); see verifier step 6b")
        try:
            sure = int(f.get("sure", 0))
        except Exception:
            sure = 0
        if st == "open" and sure < 80:
            errs.append(f"finding {fid}: only {sure}% sure; drop it or turn it into a question")
        errs += plain_problems(f"{f.get('what','')} {f.get('why','')}", f"finding {fid}")
        if st == "open":
            for k, lim in WORD_LIMITS.items():
                n = len(str(f.get(k, "")).split())
                if n > lim:
                    errs.append(f"finding {fid}: {k} is {n} words; at most {lim} (put detail in 'detail')")
            errs += check_affects(f, ctx)
            if f.get("decider") != "other" and not str(f.get("due", "")).strip():
                errs.append(f"finding {fid}: say by when it must be fixed (due); drcheck.py tidy sets the default")
            if f.get("visual"):
                errs += check_visual(f["visual"], f"finding {fid}", scr)
            elif VISUAL_AREAS.match(str(f.get("check", ""))) and f.get("decider") != "other":
                errs.append(f"finding {fid}: needs a picture (visual) because it is about a screen or a journey; the illustrator adds it")

    for qid, q in qs.items():
        opts = q.get("options", [])
        if not 2 <= len(opts) <= 3:
            errs.append(f"question {qid}: needs 2 or 3 options")
        keys = [o.get("key") for o in opts]
        if keys != ["A", "B", "C"][: len(opts)]:
            errs.append(f"question {qid}: options must be lettered A, B, C in order")
        for o in opts:
            for p in POINTS + ["label"]:
                if not str(o.get(p, "")).strip():
                    errs.append(f"question {qid} option {o.get('key')}: missing {p}")
        if q.get("suggested") not in keys:
            errs.append(f"question {qid}: suggested must be one of the options")
        if not str(q.get("why", "")).strip():
            errs.append(f"question {qid}: missing the Why line")
        if not str(q.get("text", "")).strip().endswith("?"):
            errs.append(f"question {qid}: the text must be a question ending with ?")
        errs += plain_problems(q.get("text", ""), f"question {qid}")
        if q.get("visual"):
            errs += check_visual(q["visual"], f"question {qid}", scr)
        has_ov = [bool(o.get("visual")) for o in opts]
        for o in opts:
            if o.get("visual"):
                errs += check_visual(o["visual"], f"question {qid} option {o.get('key')}", scr)
        if q.get("for", "designer") == "designer" and not all(has_ov) and not str(q.get("visual_why", "")).strip():
            errs.append(f"question {qid}: draw each option (options[].visual: a rough sketch or the real screen) so the designer can compare them by eye, or say in visual_why why no screen can show it")

    nums = [q.get("id") for q in r["questions"]]
    if nums != [f"Q{i}" for i in range(1, len(nums) + 1)]:
        errs.append(f"questions must be numbered Q1, Q2 ... in order; run: drcheck.py tidy <review.json>")
    first = [q for q in r["questions"] if q.get("in_first_message")]
    if len(first) > MAX_QUESTIONS_IN_MSG:
        errs.append(f"{len(first)} questions marked in_first_message; at most {MAX_QUESTIONS_IN_MSG}")
    want = verdict_for(r["findings"])
    if r["verdict"] != want:
        errs.append(f"verdict is {r['verdict']} but the open findings make it {want}")
    errs += plain_problems(r.get("summary", ""), "summary")
    errs += check_readable(r)
    return errs


def cmd_checks(rev=None):
    for cid, ds in load_checks().items():
        if rev and not cid.startswith(rev):
            continue
        print(cid, "/".join(sorted(ds)))


def cmd_merge(folder):
    lanes = sorted(glob.glob(os.path.join(folder, "lanes", "*.json")))
    if not lanes:
        fail([f"no lanes/*.json in {folder}"])
    base_path = os.path.join(folder, "review.base.json")
    if not os.path.exists(base_path):
        fail(["review.base.json missing: the lead writes it first (review, title, app, version, sources, context)"])
    r = json.load(open(base_path, encoding="utf-8"))
    r.setdefault("checks", []); r.setdefault("findings", []); r.setdefault("questions", []); r.setdefault("for_others", [])
    fn = qn = 0
    for p in lanes:
        lane = json.load(open(p, encoding="utf-8"))
        fmap = {}
        for f in lane.get("findings", []):
            fn += 1
            fmap[f["id"]] = f"F{fn}"
            f["id"] = f"F{fn}"
            r["findings"].append(f)
        for c in lane.get("checks", []):
            c["findings"] = [fmap.get(x, x) for x in c.get("findings", [])]
            r["checks"].append(c)
        for q in lane.get("questions", []):
            qn += 1
            q["id"] = f"Q{qn}"
            q["about"] = fmap.get(q.get("about"), q.get("about"))
            r["questions"].append(q)
        r["for_others"] += lane.get("for_others", [])
        if lane.get("context"):
            r["context"] = {**r.get("context", {}), **lane["context"]}
    order = {"blocker": 0, "high": 1, "medium": 2, "nit": 3}
    r["findings"].sort(key=lambda f: (f.get("status", "open") != "open", order.get(f.get("severity"), 9)))
    r["verdict"] = verdict_for(r["findings"])
    r.setdefault("summary", "")
    out = os.path.join(folder, "review.json")
    json.dump(r, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"merged {len(lanes)} lane(s): {len(r['checks'])} checks, {len(r['findings'])} findings, {len(r['questions'])} questions; verdict {r['verdict']}")
    print(f"wrote {out}. Now write the summary, then run: drcheck.py review {out}")


def cmd_review(path):
    r = json.load(open(path, encoding="utf-8"))
    errs = validate(r)
    if errs:
        fail(errs)
    n = lambda s: sum(1 for f in r["findings"] if f.get("status", "open") == "open" and f["severity"] == s)
    passed = sum(1 for c in r["checks"] if c["result"] == "pass")
    print(f"PASS: review {r['review']} '{r['title']}', verdict {r['verdict']}; open: {n('blocker')} blocker, {n('high')} high, {n('medium')} medium, {n('nit')} nit; {passed} checks passed; {len(r['questions'])} questions")


def cmd_message(path, mode="chat"):
    """chat: the message to the person (4 status lines). ticket: a ticket comment. note: a draft for another person."""
    t = open(path, encoding="utf-8").read()
    errs = []
    m = re.search(r"\n\*\*Q\d", t)
    head = t[: m.start()] if m else t
    body = re.sub(r"\|.*\|", "", head)
    words = len(re.findall(r"\w+", body))
    limit = {"chat": MAX_MSG_WORDS, "ticket": 220, "note": 150}[mode]
    if words > limit:
        errs = [e for e in errs if "words before the questions" not in e] + [f"{words} words before the questions; keep it under {limit}"]
    if mode == "chat":
        for label in ["Where we are", "Running now", "You need to", "Next"]:
            if label.lower() not in t.lower():
                errs.append(f"status line missing: '{label}'")
    if mode == "ticket" and not re.search(r"approve", t, re.I):
        errs.append("the ticket comment must say how to answer (Approve, or Q1 A ..., or change: ...)")
    qs = re.findall(r"^\*\*Q(\d+)", t, re.M)
    if len(qs) > MAX_QUESTIONS_IN_MSG:
        errs.append(f"{len(qs)} questions in one message; at most {MAX_QUESTIONS_IN_MSG}, the rest stay on the review page")
    for q in qs:
        part = t.split(f"**Q{q}", 1)[1].split("\n**Q", 1)[0]
        if "suggested" not in part.lower():
            errs.append(f"Q{q}: no option marked suggested")
        if "**why" not in part.lower():
            errs.append(f"Q{q}: no Why line")
        for p in ["Goal", "Customer effort", "Risk", "Team effort"]:
            if p.lower() not in part.lower():
                errs.append(f"Q{q}: the options are not compared on '{p}'")
    if "—" in t:
        errs.append("has an em dash")
    if errs:
        fail(errs)
    print(f"PASS: message ok ({words} words before questions, {len(qs)} questions)")


def cmd_tidy(path):
    """After the verifier: renumber questions Q1.. in order, keeping references, and mark the first message's questions."""
    r = json.load(open(path, encoding="utf-8"))
    old = [q["id"] for q in r["questions"]]
    m = {o: f"Q{i}" for i, o in enumerate(old, 1)}
    for q in r["questions"]:
        q["id"] = m[q["id"]]
    if not any(q.get("in_first_message") for q in r["questions"]):
        for q in r["questions"][:MAX_QUESTIONS_IN_MSG]:
            q["in_first_message"] = True
    # every open problem gets a due point, so it is tracked after sign-off (GOV.UK amber conditions)
    DUE = {"R1": {"blocker": "before Review 1 sign-off", "high": "before Review 3", "medium": "before Review 3", "nit": "when convenient"},
           "R3": {"blocker": "before sign-off", "high": "before release", "medium": "next release", "nit": "when convenient"}}
    for f in r["findings"]:
        if f.get("status", "open") == "open" and f.get("decider") != "other" and not f.get("due"):
            f["due"] = DUE.get(r.get("review"), DUE["R3"]).get(f.get("severity"), "next release")
    r["verdict"] = verdict_for(r["findings"])
    json.dump(r, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"renumbered {len(old)} questions; verdict {r['verdict']}")


def cmd_answer(path, qid, letter, who):
    r = json.load(open(path, encoding="utf-8"))
    q = next((q for q in r["questions"] if q["id"] == qid), None)
    if not q:
        fail([f"no question {qid}"])
    if letter not in [o["key"] for o in q["options"]]:
        fail([f"{letter} is not an option of {qid}"])
    q["answer"] = f"{letter} by {who}"
    json.dump(r, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"recorded {qid} = {letter}")


CAL = os.path.join(os.path.dirname(HERE), "examples", "calibration.jsonl")


def cmd_judge(path, fid, view, who, why=""):
    r = json.load(open(path, encoding="utf-8"))
    f = next((f for f in r["findings"] if f["id"] == fid), None)
    if not f or view not in ("agree", "accept", "reject"):
        fail([f"no finding {fid}, or view is not agree/accept/reject"])
    f["designer_view"] = {"view": view, "who": who, "why": why}
    json.dump(r, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{fid}: {view} by {who}")


CALLS = {"fix it": "fix", "fix": "fix", "won't fix": "wont", "wont fix": "wont", "not a problem": "no"}


def cmd_reply(path, reply_file, who):
    """Record the reply a designer copied from the review page (or wrote on the ticket in the same shape).

    Lines: a sign-off line (Approve... / Changes needed), "Q1 A, Q2 B", one line per problem
    ("F2 Won't fix (short title): reason", "F5 Not a problem: reason", "F7 Fix it"), "Change: ...".
    Won't fix and Not a problem close the problem (status accepted, with who, when and why) and need a reason.
    """
    import datetime
    r = json.load(open(path, encoding="utf-8"))
    text = open(reply_file, encoding="utf-8").read() if os.path.exists(reply_file) else reply_file
    when = datetime.date.today().isoformat()
    errs, done = [], []
    for line in [l.strip() for l in text.splitlines() if l.strip()]:
        mo = re.match(r"^(F\d+)\s+(send(?: to [^:]+)?|don.?t send)\b(?:\s*\([^)]*\))?\s*:?\s*(.*)$", line, re.I)
        if mo:
            fid, act, body = mo.group(1), mo.group(2).lower(), mo.group(3).strip()
            f = next((f for f in r["findings"] if f["id"] == fid), None)
            if not f:
                errs.append(f"{fid}: no such problem"); continue
            if f["decider"] != "other":
                errs.append(f"{fid}: this one is yours: Fix it, Won't fix or Not a problem"); continue
            if act.startswith("send"):
                if len(body.split()) < 3:
                    errs.append(f"{fid}: Send needs the message"); continue
                f["owner_call"] = {"call": "send", "message": body, "who": who, "date": when}
                done.append(f"{fid} send")
            else:
                if len(body.split()) < 3:
                    errs.append(f"{fid}: Don't send needs a reason (a few words)"); continue
                f["owner_call"] = {"call": "dont", "why": body, "who": who, "date": when}
                done.append(f"{fid} don't send")
            continue
        m = re.match(r"^(F\d+)\s+(fix it|fix|won.?t fix|not a problem)\b(?:\s*\([^)]*\))?\s*:?\s*(.*)$", line, re.I)
        if m:
            fid, call, why = m.group(1), CALLS.get(m.group(2).lower().replace("\u2019", "'"), "wont"), m.group(3).strip()
            f = next((f for f in r["findings"] if f["id"] == fid), None)
            if not f:
                errs.append(f"{fid}: no such problem"); continue
            if f["decider"] == "other" and call != "no":
                errs.append(f"{fid}: this is for {f.get('owner') or 'another owner'}; answer Send, Don't send or Not a problem"); continue
            if call != "fix" and len(why.split()) < 3:
                errs.append(f"{fid}: {m.group(2)} needs a reason (a few words)"); continue
            if call == "fix":
                f["designer_view"] = {"view": "agree", "who": who, "why": why}
            else:
                f["status"] = "accepted"
                label = "won't fix" if call == "wont" else "not a problem"
                f["accepted_by"] = f"{who}, {when}: {label}: {why}"
                f["designer_view"] = {"view": "accept" if call == "wont" else "reject", "who": who, "why": why}
            done.append(f"{fid} {call}")
            continue
        qs = re.findall(r"\b(Q\d+)\s+([A-D])\b", line)
        if qs:
            for qid, letter in qs:
                q = next((q for q in r["questions"] if q["id"] == qid), None)
                if not q or letter not in [o["key"] for o in q["options"]]:
                    errs.append(f"{qid} {letter}: no such question or option"); continue
                q["answer"] = f"{letter} by {who}, {when}"
                done.append(f"{qid} {letter}")
            continue
        if re.match(r"^(approve|changes needed)", line, re.I):
            r["sign"] = {"text": line, "who": who, "date": when}; done.append("sign-off: " + line); continue
        if line.lower().startswith("change:"):
            r.setdefault("designer_notes", []).append({"who": who, "date": when, "text": line[7:].strip()}); done.append("note"); continue
    if errs:
        fail(errs)
    r["verdict"] = verdict_for(r["findings"])
    json.dump(r, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("recorded: " + "; ".join(done) + f" · verdict now {r['verdict']}")
    cmd_learn(path)


def cmd_owners(path, out=None):
    """Write one ticket comment for the owners: the items the designer chose to send, grouped by owner, each owner tagged.

    Posted on the review ticket only when the person running the agent says "post it".
    """
    r = json.load(open(path, encoding="utf-8"))
    groups = {}
    for f in r["findings"]:
        oc = f.get("owner_call") or {}
        if f.get("decider") == "other" and f.get("status", "open") == "open" and oc.get("call") == "send":
            own = (f.get("owner") or "Owner").split(" (")[0].split(",")[0].strip()
            groups.setdefault(own, []).append(oc["message"])
    if not groups:
        print("nothing to send: no owner item has Send"); return
    page = r.get("page_url", "")
    lines = [f"**Design review, {'Review 1' if r.get('review') == 'R1' else 'Review 3'}: {r.get('title','')}: items for you**", ""]
    lines.append("These came up in the design review. They do not block the design sign-off." + (f" Review page: {page}" if page else ""))
    for own, msgs in groups.items():
        lines += ["", f"@{own}"] + [f"{i}. {m}" for i, m in enumerate(msgs, 1)]
    out = out or os.path.join(os.path.dirname(path), "MSG_owners_ticket.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"wrote {out}: {sum(len(v) for v in groups.values())} item(s) for {', '.join(groups)}")


def cmd_learn(path, cal=None):
    """Every designer answer and view becomes one record. One in four goes to the test split and is never shown to reviewers."""
    cal = cal or CAL
    import hashlib
    r = json.load(open(path, encoding="utf-8"))
    case = f'{r.get("title")} {r.get("review")} {r.get("version")}'
    have = set()
    if os.path.exists(cal):
        have = {json.loads(l)["key"] for l in open(cal, encoding="utf-8") if l.strip()}
    rows = []
    for f in r["findings"]:
        dv = f.get("designer_view")
        if dv:
            rows.append({"kind": "finding", "check": f["check"], "lane": f.get("lane"), "agent": f"{f['severity']}: {f['what']}",
                         "designer": dv["view"], "who": dv["who"], "why": dv.get("why", ""), "id": f["id"]})
    for q in r["questions"]:
        ans = str(q.get("answer", "")).strip()
        if ans and not ans.lower().startswith("all suggestions"):
            picked = ans.split()[0]
            rows.append({"kind": "question", "check": q.get("about"), "agent": f"suggested {q['suggested']}: {q['text'][:120]}",
                         "designer": "agree" if picked == q["suggested"] else "reject", "who": ans, "why": "", "id": q["id"]})
    n = 0
    with open(cal, "a", encoding="utf-8") as out:
        for row in rows:
            key = hashlib.sha1(f"{case}|{row['kind']}|{row['id']}".encode()).hexdigest()[:12]
            if key in have:
                continue
            row.update(key=key, case=case, date=r.get("reviewed_at", ""), split="test" if int(key, 16) % 4 == 0 else "train")
            out.write(json.dumps(row, ensure_ascii=False) + "\n"); n += 1
    print(f"added {n} records to {cal}")


def cmd_stats(cal=CAL):
    load_checks()
    if not os.path.exists(cal):
        print("no calibration records yet"); return
    rows = [json.loads(l) for l in open(cal, encoding="utf-8") if l.strip()]
    per = {}
    for row in rows:
        k = (row["kind"], row["check"])
        a, t = per.get(k, (0, 0))
        per[k] = (a + (row["designer"] in ("agree", "accept")), t + 1)  # accept: real, but not fixed now
    f_ag = sum(a for (k, _), (a, t) in per.items() if k == "finding"); f_t = sum(t for (k, _), (a, t) in per.items() if k == "finding")
    q_ag = sum(a for (k, _), (a, t) in per.items() if k == "question"); q_t = sum(t for (k, _), (a, t) in per.items() if k == "question")
    print(f"{len(rows)} records · findings designers kept: {f_ag}/{f_t} · suggested option picked: {q_ag}/{q_t}")
    for (kind, chk), (a, t) in sorted(per.items(), key=lambda x: x[1][0] / x[1][1]):
        tag = ""
        if chk in TRIAL:
            tag = " · trial: " + ("ready to leave trial" if t >= 30 and a / t >= 0.9 else f"needs {max(0, 30 - t)} more cases at 90%+")
        print(f"  {kind:8} {chk}: {a}/{t} agreed ({round(100 * a / t)}%){tag}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    c = a[0]
    if c == "checks":
        cmd_checks(a[1] if len(a) > 1 else None)
    elif c == "merge" and len(a) == 2:
        cmd_merge(a[1])
    elif c == "review" and len(a) == 2:
        cmd_review(a[1])
    elif c == "message" and len(a) in (2, 3):
        cmd_message(a[-1], a[1].lstrip("-") if len(a) == 3 else "chat")
    elif c == "tidy" and len(a) == 2:
        cmd_tidy(a[1])
    elif c == "answer" and len(a) == 5:
        cmd_answer(*a[1:])
    elif c == "judge" and len(a) in (5, 6):
        cmd_judge(*a[1:])
    elif c == "reply" and len(a) == 4:
        cmd_reply(*a[1:])
    elif c == "owners" and len(a) in (2, 3):
        cmd_owners(*a[1:])
    elif c == "learn" and len(a) in (2, 3):
        cmd_learn(*a[1:])
    elif c == "stats" and len(a) in (1, 2):
        cmd_stats(*a[1:])
    else:
        print(__doc__); sys.exit(2)
