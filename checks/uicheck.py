#!/usr/bin/env python3
"""Screen-data checks for Review 3 (the built app).

Plain words: reads the screen data saved with each screenshot (Android UI dumps)
and measures what can be measured, so the agent does not guess:
  - tap targets smaller than 48 dp (check R3-V2);
  - tappable things with no label a screen reader can say (accessibility);
  - text lines that look like placeholders or raw codes (check R3-W1).

Usage:
  uicheck.py <capture-folder>            the folder with flow.json and the .xml dumps
  uicheck.py <capture-folder> --json     machine-readable result (for the reviewer)
  --skip-screen <regex> / --skip-text <regex>   change what counts as test scaffolding

The density comes from flow.json ("density"); else pass --density 2.625.
"""
import json, os, re, sys
import xml.etree.ElementTree as ET

MIN_DP = 48
PLACEHOLDER = re.compile(r"(\{\{?\s*\w+\s*\}?\}|%[sd]|\bnull\b|\bundefined\b|\bTODO\b|lorem|<[a-z_]+>|\$\{\w+\})", re.I)
RAW_CODE = re.compile(r"\b[A-Z]{2,}_[A-Z_]{2,}\b|\b[a-z]+(_[a-z]+){2,}\b")
# Solution to Design test builds add a test menu, "TEST" buttons and drawn WhatsApp screens.
# They are not part of the design, so they are skipped by default (change with --skip-screen / --skip-text).
SKIP_SCREEN = r"(^s2d-|^home$|-wa$|-wa-|^wa-)"
SKIP_TEXT = r"(^TEST\b|TEST ▶|privacy_guard|^story:|^origin:|asked_to_delete|^HF-\d|^S2D$|^CC-\d|^ML-\d)"


MAX_WORDS = 15  # GOV.UK and low-literacy guidance: short sentences


def bounds(s):
    n = list(map(int, re.findall(r"-?\d+", s or "")))
    return n if len(n) == 4 else None


def has_label(node):
    for n in node.iter():
        if (n.get("text") or "").strip() or (n.get("content-desc") or "").strip():
            return True
    return False


def is_test(node, skip_text):
    for n in node.iter():
        t = (n.get("text") or n.get("content-desc") or "").strip()
        if t and re.search(skip_text, t):
            return True
    return False


def check_screen(xml_path, density, pkg, skip_text=SKIP_TEXT):
    out = {"small_targets": [], "no_label": [], "suspect_text": [], "long_text": [], "offscreen": []}
    try:
        root = ET.parse(xml_path).getroot()
    except Exception as e:
        out["error"] = str(e)
        return out
    first = root.find("node")
    screen_w = (bounds(first.get("bounds")) or [0, 0, 0, 0])[2] if first is not None else 0
    for n in root.iter("node"):
        if pkg and n.get("package") and n.get("package") != pkg:
            continue
        b = bounds(n.get("bounds"))
        t = (n.get("text") or "").strip()
        if t and re.search(skip_text, t):
            continue
        if t and (PLACEHOLDER.search(t) or RAW_CODE.search(t)):
            out["suspect_text"].append(t[:80])
        if t:
            # reading load (R3-W3): a sentence over MAX_WORDS words
            for sent in re.split(r"[।.?!\n]+", t):
                nw = len(sent.split())
                if nw > MAX_WORDS:
                    out["long_text"].append({"words": nw, "text": sent.strip()[:80]})
            # low-end phone (R3-V8): text outside the screen's width
            if b and screen_w and (b[0] < 0 or b[2] > screen_w + 1):
                out["offscreen"].append({"text": t[:40], "bounds": n.get("bounds")})
        if n.get("clickable") != "true" or not b or is_test(n, skip_text):
            continue
        w, h = (b[2] - b[0]) / density, (b[3] - b[1]) / density
        if w <= 0 or h <= 0:
            continue
        label = (t or n.get("content-desc") or "").strip()
        if not label:
            for c in n.iter():
                label = (c.get("text") or c.get("content-desc") or "").strip()
                if label:
                    break
        if w < MIN_DP or h < MIN_DP:
            out["small_targets"].append({"label": label[:40] or "(no label)", "dp": [round(w), round(h)]})
        if not has_label(n):
            out["no_label"].append({"dp": [round(w), round(h)], "bounds": n.get("bounds")})
    return out


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    folder = a[0]
    as_json = "--json" in a
    density = None
    skip_screen = a[a.index("--skip-screen") + 1] if "--skip-screen" in a else SKIP_SCREEN
    skip_text = a[a.index("--skip-text") + 1] if "--skip-text" in a else SKIP_TEXT
    if "--density" in a:
        density = float(a[a.index("--density") + 1])
    flow_path = os.path.join(folder, "flow.json")
    screens, pkg = {}, None
    if os.path.exists(flow_path):
        flow = json.load(open(flow_path, encoding="utf-8"))
        density = density or flow.get("density")
        pkg = flow.get("package")
        for sid, s in flow.get("screens", {}).items():
            if s.get("xml"):
                screens[sid] = os.path.join(folder, s["xml"])
    else:
        for f in sorted(os.listdir(folder)):
            if f.endswith(".xml"):
                screens[f[:-4]] = os.path.join(folder, f)
    if not density:
        print("Need the screen density: add --density (for example 2.625)."); sys.exit(2)
    result, totals = {}, {"screens": 0, "small_targets": 0, "no_label": 0, "suspect_text": 0, "long_text": 0, "offscreen": 0, "missing_xml": 0}
    skipped = 0
    for sid, p in screens.items():
        if skip_screen and re.search(skip_screen, sid):
            skipped += 1
            continue
        if not os.path.exists(p):
            totals["missing_xml"] += 1
            continue
        r = check_screen(p, density, pkg, skip_text)
        totals["screens"] += 1
        for k in ("small_targets", "no_label", "suspect_text", "long_text", "offscreen"):
            totals[k] += len(r[k])
        if any(r[k] for k in ("small_targets", "no_label", "suspect_text", "long_text", "offscreen")) or r.get("error"):
            result[sid] = r
    if as_json:
        print(json.dumps({"totals": totals, "density": density, "screens": result}, ensure_ascii=False, indent=1))
        return
    print(f"{totals['screens']} screens read (density {density}); {skipped} test or WhatsApp screens skipped; {totals['missing_xml']} with no screen data")
    print(f"tap targets under {MIN_DP} dp: {totals['small_targets']} · tappable with no label: {totals['no_label']} · suspect text: {totals['suspect_text']} · sentences over {MAX_WORDS} words: {totals['long_text']} · off screen: {totals['offscreen']}")
    # The same issue on many screens is one issue: group it.
    groups = {}
    for sid, r in result.items():
        for x in r["small_targets"]:
            groups.setdefault(("small tap target", f"{x['label']} {x['dp'][0]}x{x['dp'][1]}dp"), []).append(sid)
        for x in r["no_label"]:
            groups.setdefault(("tappable, no label", f"{x['dp'][0]}x{x['dp'][1]}dp at {x['bounds']}"), []).append(sid)
        for t in r["suspect_text"]:
            groups.setdefault(("suspect text", t), []).append(sid)
        for x in r["long_text"]:
            groups.setdefault(("long sentence", f"{x['words']} words: {x['text']}"), []).append(sid)
        for x in r["offscreen"]:
            groups.setdefault(("off screen", f"{x['text']} at {x['bounds']}"), []).append(sid)
    print(f"unique issues: {len(groups)}")
    for (kind, what), sids in sorted(groups.items(), key=lambda g: -len(g[1]))[:25]:
        print(f"  {kind}: {what} · on {len(sids)} screen(s), e.g. {', '.join(sids[:3])}")
    return
    for sid, r in list(result.items())[:40]:
        bits = []
        if r["small_targets"]:
            bits.append("small: " + ", ".join(f"{x['label']} {x['dp'][0]}x{x['dp'][1]}dp" for x in r["small_targets"][:4]))
        if r["no_label"]:
            bits.append(f"no label: {len(r['no_label'])}")
        if r["suspect_text"]:
            bits.append("text: " + " | ".join(r["suspect_text"][:3]))
        print(f"  {sid}: " + " · ".join(bits))
    if len(result) > 40:
        print(f"  ... and {len(result) - 40} more screens (use --json)")


if __name__ == "__main__":
    main()
