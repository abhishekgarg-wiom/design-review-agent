"""Find screen images and the exact spot of an element on them.

Plain words: given a screen id (like "hf3-chat") and the review's screen folders,
find its picture; given the words on a button, find where that button is, so the
review page can draw a box around it.
"""
import json, os, re
import xml.etree.ElementTree as ET


class Screens:
    def __init__(self, dirs):
        self.map = {}  # id -> {"png", "xml", "size"}
        for d in dirs or []:
            d = os.path.expanduser(d)
            if not os.path.isdir(d):
                continue
            flow = os.path.join(d, "flow.json")
            if os.path.exists(flow):
                f = json.load(open(flow, encoding="utf-8"))
                size = f.get("device_px")
                for sid, s in f.get("screens", {}).items():
                    if s.get("png"):
                        self.map.setdefault(sid, {"png": os.path.join(d, s["png"]),
                                                  "xml": os.path.join(d, s["xml"]) if s.get("xml") else None,
                                                  "size": size})
            for fn in sorted(os.listdir(d)):
                if fn.lower().endswith((".png", ".webp", ".jpg")):
                    sid = os.path.splitext(fn)[0]
                    x = os.path.join(d, sid + ".xml")
                    self.map.setdefault(sid, {"png": os.path.join(d, fn), "xml": x if os.path.exists(x) else None, "size": None})

    def has(self, sid):
        return sid in self.map and os.path.exists(self.map[sid]["png"])

    def get(self, sid):
        return self.map.get(sid)

    def find_text(self, sid, text):
        """Box [x1,y1,x2,y2] in screen pixels of the element showing `text` (its nearest tappable parent), or None."""
        s = self.map.get(sid)
        if not s or not s.get("xml") or not os.path.exists(s["xml"]):
            return None
        try:
            root = ET.parse(s["xml"]).getroot()
        except Exception:
            return None
        parent = {c: p for p in root.iter() for c in p}
        want = norm(text)
        best = None
        for n in root.iter("node"):
            t = norm(n.get("text") or n.get("content-desc") or "")
            if not t:
                continue
            if t == want or (want and want in t):
                score = 0 if t == want else 1
                if best is None or score < best[0]:
                    best = (score, n)
        if not best:
            return None
        n = best[1]
        m = n
        while m is not None and m.get("clickable") != "true":
            m = parent.get(m)
        node = m if m is not None and m.get("bounds") else n
        b = list(map(int, re.findall(r"-?\d+", node.get("bounds") or "")))
        return b if len(b) == 4 else None


def norm(t):
    return re.sub(r"\s+", " ", (t or "").strip()).lower()
