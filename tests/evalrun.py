#!/usr/bin/env python3
"""Score a review against a test case with known answers.

Plain words: did the review find the problems people actually found (recall),
and did it raise agreed decisions as problems (false alarms)? Run it on every
release, on every case in tests/golden/, and write the numbers in CHANGELOG.

Usage: evalrun.py <expected.json> <review.json> [<review.json> ...]
"""
import json, sys


def text_of(x):
    keys = ("what", "why", "detail", "suggestion", "text", "evidence", "where", "rule")
    return " ".join(json.dumps(x.get(k, ""), ensure_ascii=False) for k in keys).lower()


def score(exp, r):
    case = exp[r["review"]]
    linked = {}  # a check that fails by pointing at a finding filed under another check still counts
    for c in r["checks"]:
        for fid in c.get("findings", []):
            linked.setdefault(fid, set()).add(c["id"])
    items = [f for f in r["findings"] if f.get("status") != "dropped"] + [dict(q, check=q.get("about")) for q in r.get("questions", [])]
    found, missed = [], []
    for g in case["must_find"]:
        hit = next((i for i in items if ({i.get("check")} | linked.get(i.get("id"), set())) & set(g["checks"]) and any(k.lower() in text_of(i) for k in g["any"])), None)
        hit = hit or next((i for i in items if any(k.lower() in text_of(i) for k in g["any"]) and str(i.get("check", "")).split("-")[0] == r["review"] and i.get("check") in g["checks"]), None)
        (found if hit else missed).append((g, hit))
    alarms = []
    for n in case.get("must_not_flag", []):
        for f in r["findings"]:
            if f.get("status", "open") == "open" and f.get("decider") != "other" and any(k.lower() in text_of(f) for k in n["any"]):
                alarms.append((n, f))
    return found, missed, alarms


def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(2)
    exp = json.load(open(sys.argv[1], encoding="utf-8"))
    tot_f = tot_g = tot_a = 0
    for p in sys.argv[2:]:
        r = json.load(open(p, encoding="utf-8"))
        found, missed, alarms = score(exp, r)
        n = len(found) + len(missed)
        tot_f += len(found); tot_g += n; tot_a += len(alarms)
        print(f"{r['review']} · {r['title']}: found {len(found)} of {n} known problems · {len(alarms)} false alarm(s)")
        for g, hit in found:
            print(f"  found  {g['id']} ({', '.join(g['checks'])}) as {hit.get('id')}")
        for g, _ in missed:
            print(f"  MISSED {g['id']} ({', '.join(g['checks'])}){' [trial check]' if g.get('trial') else ''}: {g['source']}")
        for nn, f in alarms:
            print(f"  ALARM  {nn['id']} raised as {f['id']}: {nn['why']}")
    print(f"TOTAL recall {tot_f}/{tot_g} ({round(100 * tot_f / max(tot_g, 1))}%) · false alarms {tot_a}")


if __name__ == "__main__":
    main()
