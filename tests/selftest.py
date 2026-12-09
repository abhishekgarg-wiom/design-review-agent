#!/usr/bin/env python3
"""Self-test: the checker must accept a good review and catch each kind of bad one."""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "checks")); import drcheck

SCR = tempfile.mkdtemp()
from PIL import Image
for sid in ("hf3-chat", "hf2-chat", "cc12"):
    Image.new("RGB", (360, 800), "white").save(os.path.join(SCR, sid + ".png"))
Image.new("RGB", (1440, 900), "white").save(os.path.join(SCR, "d1440-page.png"))
open(os.path.join(SCR, "hf3-chat.xml"), "w").write('<hierarchy><node text="" clickable="true" bounds="[10,500][350,545]"><node text="Call engineer" clickable="false" bounds="[20,510][200,530]"/></node></hierarchy>')

def good():
    checks = drcheck.load_checks()
    cs = []
    for cid, ds in checks.items():
        if not cid.startswith("R3-"): continue
        d = "agent" if "agent" in ds else "designer"
        cs.append({"id": cid, "lane": "x", "decider": d, "result": "pass" if d == "agent" else "for_designer", "evidence": ["screen cc1"], "note": "ok"})
    sk = lambda k: {"kind": "sketch", "screens": [{"title": "Screen", "rows": [{"t": "h", "text": "Heading"}, {"t": "box", "text": "Option " + k, "new": True}, {"t": "btn", "text": "OK"}]}]}
    opt = lambda k: {"key": k, "label": "Option " + k, "goal": "g", "customer_effort": "c", "risk": "r", "team_effort": "t", "visual": sk(k)}
    qs = [{"id": f"Q{i}", "about": c["id"], "text": "Which way?", "options": [opt("A"), opt("B")], "suggested": "A", "why": "Because.", "for": "designer", "answer": ""}
          for i, c in enumerate([c for c in cs if c["decider"] == "designer"], 1)]
    f = {"id": "F1", "check": "R3-V2", "lane": "visual", "what": "Chat buttons are 45 dp tall.", "why": "Hard to tap for many customers.", "rule": "R3-V2", "evidence": ["hf3-chat"], "where": ["hf3-chat"], "severity": "medium", "sure": 95, "decider": "agent", "status": "open", "due": "before release", "affects": {"part": "quality", "how": "Small buttons are missed"},
         "visual": {"kind": "screen", "shots": [{"screen": "hf3-chat", "mark": {"text": "Call engineer"}, "label": "45 dp, needs 48"}]}}
    for c in cs:
        if c["id"] == "R3-V2": c["result"] = "fail"; c["findings"] = ["F1"]
    return {"screens": [SCR], "review": "R3", "title": "Test", "app": "customer app", "version": "v1", "sources": [], "context": {"customer": "c", "problem": "p", "goal": "g", "in_short": "A short line.", "solution": "What we build.", "jobs": {"functional": "Get the refund."}, "chain_steps": [{"step": "One"}, {"step": "Two", "weak": "May fail"}, {"step": "Goal moves"}], "numbers": [{"value": "64%", "label": "fail today"}], "terms": [{"term": "dp", "means": "Android size unit"}, {"term": "Return code", "means": "Code the customer reads out"}, {"term": "Carry fee", "means": "Fee for a late pickup"}]},
            "works": [{"what": "The code reaches all three channels", "evidence": "hf3-chat"}], "diagnosis": {"status": "attached", "name": "Brief", "where": "ticket"}, "checks": cs, "findings": [f], "questions": qs, "for_others": [], "verdict": "ready_to_sign", "summary": "Ready to sign, one medium problem."}

bad = {
 "designer check passed by agent": lambda r: [c.update(result="pass") for c in r["checks"] if c["id"] == "R3-T1"],
 "finding with no evidence": lambda r: r["findings"][0].update(evidence=[]),
 "low confidence finding": lambda r: r["findings"][0].update(sure=60),
 "wrong verdict": lambda r: r["findings"][0].update(severity="high", confirms="3/3"),
 "question without suggestion": lambda r: r["questions"][0].update(suggested="Z"),
 "option missing team effort": lambda r: r["questions"][0]["options"][0].update(team_effort=""),
 "check missing": lambda r: r["checks"].pop(),
 "em dash in summary": lambda r: r.update(summary="Ready — sign."),
 "code word in finding": lambda r: r["findings"][0].update(what="DD-11 is wrong"),
 "fixed without fixed_by": lambda r: r["findings"][0].update(status="fixed"),
 "questions not numbered in order": lambda r: r["questions"][0].update(id="Q9"),
 "screen problem without a picture": lambda r: r["findings"][0].pop("visual"),
 "picture of a screen that does not exist": lambda r: r["findings"][0]["visual"]["shots"][0].update(screen="nope"),
 "box on words not on the screen": lambda r: r["findings"][0]["visual"]["shots"][0].update(mark={"text": "Pay now"}),
 "flow without the broken step": lambda r: r["findings"][0].update(visual={"kind": "flow", "flow": [{"screen": "hf2-chat"}, {"screen": "hf3-chat"}, {"screen": "cc12"}]}),
 "no word list": lambda r: r["context"].pop("terms"),
 "insider word not explained": lambda r: r["context"].update(terms=[t for t in r["context"]["terms"] if t["term"] != "dp"] + [{"term": "x", "means": "y"}]),
 "question too long": lambda r: r["questions"][0].update(text=" ".join(["word"] * 30) + "?"),
 "file name in a question": lambda r: r["questions"][0].update(text="Per REVIEW3_DETAILS line 54, which?"),
 "option label too long": lambda r: r["questions"][0]["options"][0].update(label=" ".join(["word"] * 14)),
 "summary count differs from the page": lambda r: (r["findings"].append(dict(r["findings"][0], id="F9", decider="other", owner="PM")), r.update(summary="Ready. 3 items are for the PM and do not block you.")),
 "no project overview": lambda r: r["context"].pop("in_short"),
 "solution not written as steps": lambda r: r["context"].update(chain_steps=[{"step": "One"}]),
 "problem not linked to the project": lambda r: r["findings"][0].pop("affects"),
 "link to a step that does not exist": lambda r: r["findings"][0].update(affects={"part": "step:9", "how": "x"}),
 "no diagnosis status": lambda r: r.pop("diagnosis"),
 "diagnosis not attached and assigner not asked": lambda r: r["diagnosis"].update(status="found_unlabelled", assigner="Bhavin"),
 "wide desktop screenshot": lambda r: r["findings"][0]["visual"]["shots"].append({"screen": "d1440-page", "mark": {"box": [1, 1, 50, 50]}}),
 "dropped as already decided": lambda r: r["findings"][0].update(status="dropped", dropped_why="already decided by the PM"),
 "accepted without who": lambda r: r["findings"][0].update(status="accepted"),
 "high not confirmed three times": lambda r: (r["findings"][0].update(severity="high"), r.update(verdict="changes_needed")),
 "nothing said about what works": lambda r: r.pop("works"),
 "open problem with no due point": lambda r: r["findings"][0].pop("due"),
 "too many words": lambda r: r["findings"][0].update(what=" ".join(["word"] * 30)),
 "question options not drawn": lambda r: [o.pop("visual") for o in r["questions"][0]["options"]],
 "sketch screen with nothing on it": lambda r: r["questions"][0]["options"][0].update(visual={"kind": "sketch", "screens": [{"title": "x", "rows": []}]}),
}
ok = drcheck.validate(good())
assert not ok, ok
print("good review: accepted")
r = good(); r["findings"][0].update(severity="high", decider="other", owner="PM")
assert drcheck.verdict_for(r["findings"]) == "ready_to_sign", "an item for other people must not block"
print("items for other people do not block: ok")
failed = 0
for name, mut in bad.items():
    r = good(); mut(r); errs = drcheck.validate(r)
    print(("caught" if errs else "MISSED") + ": " + name + (" -> " + errs[0] if errs else ""))
    failed += not errs
td = tempfile.mkdtemp(); p = os.path.join(td, "review.json"); json.dump(good(), open(p, "w"))
subprocess.run([sys.executable, os.path.join(ROOT, "page", "build_review_page.py"), p], check=True, stdout=subprocess.DEVNULL)
assert os.path.getsize(os.path.join(td, "REVIEW_PAGE.html")) > 3000
print("review page: built")
import shutil
if shutil.which("node"):
    html_ = open(os.path.join(td, "REVIEW_PAGE.html"), encoding="utf-8").read()
    js = os.path.join(td, "page.js"); open(js, "w").write(html_[html_.rindex("<script>") + 8:html_.rindex("</script>")])
    ok_js = subprocess.run(["node", "--check", js], capture_output=True, text=True)
    print("page script: " + ("valid" if ok_js.returncode == 0 else "BROKEN " + ok_js.stderr.splitlines()[0] if ok_js.stderr else "BROKEN"))
    failed += ok_js.returncode != 0
else:
    print("page script: not checked (node not installed)")
# The designer's reply from the page: a won't fix needs a reason and closes the problem; others' items are refused
fid = good()["findings"][0]["id"]
def reply(text):
    rp = os.path.join(td, "reply.json"); json.dump(good(), open(rp, "w"))
    res = subprocess.run([sys.executable, "-c", f"import sys;sys.path.insert(0,{os.path.join(ROOT,'checks')!r});import drcheck;drcheck.CAL={os.path.join(td,'cal.jsonl')!r};drcheck.cmd_reply({rp!r},{text!r},'Designer')"], capture_output=True, text=True)
    return res.returncode, json.load(open(rp))
code2, rr2 = reply(f"Approve\n{fid} Won't fix: for the customer they are all the same")
f2 = next(f for f in rr2["findings"] if f["id"] == fid)
short_refused = reply(f"{fid} Not a problem: no")[0] != 0
closed = code2 == 0 and f2["status"] == "accepted" and "won't fix" in f2["accepted_by"] and not drcheck.validate(rr2)
print(("caught" if short_refused else "MISSED") + ": not a problem without a reason")
print(("ok" if closed else "BROKEN") + ": won't fix with a reason closes the problem and the review still passes")
failed += (not short_refused) + (not closed)
# Owner items: Send carries the message, Don't send needs a reason, and the owners' ticket comment groups them
def reply_other(text):
    g = good(); g["findings"].append(dict(g["findings"][0], id="F8", decider="other", owner="Shreyansh Ranjan (PM)", visual={"kind": "none", "why": "plan"}))
    rp = os.path.join(td, "reply2.json"); json.dump(g, open(rp, "w"))
    res = subprocess.run([sys.executable, "-c", f"import sys;sys.path.insert(0,{os.path.join(ROOT,'checks')!r});import drcheck;drcheck.CAL={os.path.join(td,'cal.jsonl')!r};drcheck.cmd_reply({rp!r},{text!r},'Designer');drcheck.cmd_owners({rp!r})"], capture_output=True, text=True)
    return res.returncode, rp
c3, rp3 = reply_other("F8 Send to Shreyansh: please add a target and a date to the goal")
sent = c3 == 0 and "@Shreyansh Ranjan" in open(os.path.join(td, "MSG_owners_ticket.md")).read()
dont_refused = reply_other("F8 Don't send: no")[0] != 0
own_on_mine = reply_other(f"{fid} Send to PM: please fix this one now")[0] != 0
print(("ok" if sent else "BROKEN") + ": send to owner goes into one tagged ticket comment")
print(("caught" if dont_refused else "MISSED") + ": don't send without a reason")
print(("caught" if own_on_mine else "MISSED") + ": send used on the designer's own problem")
failed += (not sent) + (not dont_refused) + (not own_on_mine)
sys.exit(1 if failed else 0)
