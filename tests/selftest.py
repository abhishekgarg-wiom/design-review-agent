#!/usr/bin/env python3
"""Self-test: the checker must accept a good review and catch each kind of bad one."""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "checks")); import drcheck

SCR = tempfile.mkdtemp()
from PIL import Image
for sid in ("hf3-chat", "hf2-chat", "cc12"):
    Image.new("RGB", (360, 800), "white").save(os.path.join(SCR, sid + ".png"))
open(os.path.join(SCR, "hf3-chat.xml"), "w").write('<hierarchy><node text="" clickable="true" bounds="[10,500][350,545]"><node text="Call engineer" clickable="false" bounds="[20,510][200,530]"/></node></hierarchy>')

def good():
    checks = drcheck.load_checks()
    cs = []
    for cid, ds in checks.items():
        if not cid.startswith("R3-"): continue
        d = "agent" if "agent" in ds else "designer"
        cs.append({"id": cid, "lane": "x", "decider": d, "result": "pass" if d == "agent" else "for_designer", "evidence": ["screen cc1"], "note": "ok"})
    opt = lambda k: {"key": k, "label": "Option " + k, "goal": "g", "customer_effort": "c", "risk": "r", "team_effort": "t"}
    qs = [{"id": f"Q{i}", "about": c["id"], "text": "Which way?", "options": [opt("A"), opt("B")], "suggested": "A", "why": "Because.", "for": "designer", "answer": ""}
          for i, c in enumerate([c for c in cs if c["decider"] == "designer"], 1)]
    f = {"id": "F1", "check": "R3-V2", "lane": "visual", "what": "Chat buttons are 45 dp tall.", "why": "Hard to tap for many customers.", "rule": "R3-V2", "evidence": ["hf3-chat"], "where": ["hf3-chat"], "severity": "medium", "sure": 95, "decider": "agent", "status": "open", "affects": {"part": "quality", "how": "Small buttons are missed"},
         "visual": {"kind": "screen", "shots": [{"screen": "hf3-chat", "mark": {"text": "Call engineer"}, "label": "45 dp, needs 48"}]}}
    for c in cs:
        if c["id"] == "R3-V2": c["result"] = "fail"; c["findings"] = ["F1"]
    return {"screens": [SCR], "review": "R3", "title": "Test", "app": "customer app", "version": "v1", "sources": [], "context": {"customer": "c", "problem": "p", "goal": "g", "in_short": "A short line.", "solution": "What we build.", "jobs": {"functional": "Get the refund."}, "chain_steps": [{"step": "One"}, {"step": "Two", "weak": "May fail"}, {"step": "Goal moves"}], "numbers": [{"value": "64%", "label": "fail today"}]},
            "diagnosis": {"status": "attached", "name": "Brief", "where": "ticket"}, "checks": cs, "findings": [f], "questions": qs, "for_others": [], "verdict": "ready_to_sign", "summary": "Ready to sign, one medium problem."}

bad = {
 "designer check passed by agent": lambda r: [c.update(result="pass") for c in r["checks"] if c["id"] == "R3-T1"],
 "finding with no evidence": lambda r: r["findings"][0].update(evidence=[]),
 "low confidence finding": lambda r: r["findings"][0].update(sure=60),
 "wrong verdict": lambda r: r["findings"][0].update(severity="high"),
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
 "no project overview": lambda r: r["context"].pop("in_short"),
 "solution not written as steps": lambda r: r["context"].update(chain_steps=[{"step": "One"}]),
 "problem not linked to the project": lambda r: r["findings"][0].pop("affects"),
 "link to a step that does not exist": lambda r: r["findings"][0].update(affects={"part": "step:9", "how": "x"}),
 "no diagnosis status": lambda r: r.pop("diagnosis"),
 "diagnosis not attached and assigner not asked": lambda r: r["diagnosis"].update(status="found_unlabelled", assigner="Bhavin"),
 "too many words": lambda r: r["findings"][0].update(what=" ".join(["word"] * 30)),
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
sys.exit(1 if failed else 0)
