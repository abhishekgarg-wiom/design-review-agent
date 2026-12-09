"""Draw problems on screens for the review page.

Plain words: puts each screen picture into the page once (small WebP), draws a
numbered red box on the exact spot, and lays journeys out as screens joined by
arrows with the broken or missing step in red.
"""
import base64, hashlib, html, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "checks"))
from screens import Screens  # noqa: E402

try:
    from PIL import Image
except Exception:  # Pillow missing: pages still build, without pictures
    Image = None


def e(x):
    return html.escape(str(x if x is not None else ""))


class Painter:
    def __init__(self, dirs, width=360):
        self.scr = Screens(dirs)
        self.width = width
        self.css = {}  # path -> (class, w, h)

    def _img(self, path):
        if path in self.css:
            return self.css[path]
        if Image is None or not os.path.exists(path):
            return None
        im = Image.open(path).convert("RGB")
        w, h = im.size
        nh = round(h * self.width / w)
        buf = io.BytesIO()
        im.resize((self.width, nh)).save(buf, "WEBP", quality=72)
        cls = "i" + hashlib.md5(path.encode()).hexdigest()[:10]
        self.css[path] = (cls, w, h, base64.b64encode(buf.getvalue()).decode())
        return self.css[path]

    def style(self):
        return "".join(f".{c}{{background-image:url(data:image/webp;base64,{b})}}" for c, w, h, b in self.css.values())

    def box_of(self, shot):
        s = self.scr.get(shot.get("screen"))
        mk = shot.get("mark") or {}
        if not s:
            return None, None
        img = self._img(s["png"])
        if not img:
            return None, None
        _, iw, ih, _ = img
        if mk.get("box"):
            return mk["box"], (iw, ih)
        if mk.get("text"):
            b = self.scr.find_text(shot["screen"], mk["text"])
            if b:
                return b, tuple(s.get("size") or (iw, ih))
        return None, None

    def screen(self, shot, n=None, cls="", size="m"):
        """One phone screen with the spot boxed. size: m (problem card) or s (flow step, gallery)."""
        s = self.scr.get(shot.get("screen"))
        img = self._img(s["png"]) if s else None
        label = shot.get("label") or ""
        if not img:
            return f'<div class="ph {size} {cls} noimg"><span>{e(shot.get("screen"))}</span></div>'
        c, iw, ih, _ = img
        box, ref = self.box_of(shot)
        mark = ""
        if box and ref:
            rw, rh = ref
            x1, y1, x2, y2 = box
            pad = 0.006
            l, t = max(0, x1 / rw - pad), max(0, y1 / rh - pad)
            w, h = min(1 - l, (x2 - x1) / rw + 2 * pad), min(1 - t, (y2 - y1) / rh + 2 * pad)
            badge = f'<b class="num">{e(n)}</b>' if n else ""
            mark = f'<div class="mk" style="left:{l*100:.2f}%;top:{t*100:.2f}%;width:{w*100:.2f}%;height:{h*100:.2f}%">{badge}</div>'
        cap = f'<div class="cap">{e(label)}</div>' if label else ""
        dev = " dev" if ih > iw * 1.3 else " wide"  # a phone screen gets a phone frame; a wide page does not
        return f'<figure class="ph {size} {cls}{dev}"><div class="scr {c}" style="aspect-ratio:{iw}/{ih}">{mark}</div>{cap}</figure>'

    def flow(self, steps, size="s"):
        out = []
        for i, st in enumerate(steps):
            bad = st.get("broken") or "missing" in st
            if i:
                dash = 'stroke-dasharray="5 4"' if bad else ""
                cls = "arr bad" if bad else "arr"
                out.append(f'<div class="{cls}" aria-hidden="true"><svg viewBox="0 0 40 16" width="30" height="16"><path d="M2 8h30" stroke-width="3" fill="none" {dash}/><path d="M28 2l9 6-9 6" fill="none" stroke-width="3"/></svg></div>')
            if "missing" in st:
                out.append(f'<div class="step miss"><div class="ph {size} gap"><span>Missing</span><p>{e(st["missing"])}</p></div></div>')
                continue
            cap = e(st.get("caption", ""))
            note = f'<div class="note">{e(st["note"])}</div>' if st.get("note") else ""
            shot = {"screen": st.get("screen"), "mark": st.get("mark")}
            out.append(f'<div class="step{" broken" if st.get("broken") else ""}">{self.screen(shot, "!" if st.get("broken") else None, size=size)}<div class="sc">{cap}</div>{note}</div>')
        return f'<div class="flow">{"".join(out)}</div>'

    def sketch(self, v):
        """A rough wireframe of one option: 1 to 3 small phone screens drawn from simple rows.
        Rows marked "new" are outlined in pink: what this option adds or changes."""
        scrs = v.get("screens") or []
        out = []
        for i, sc in enumerate(scrs):
            if i:
                out.append('<div class="sk-arr" aria-hidden="true">&rarr;</div>')
            if sc.get("kind") == "push" or sc.get("lock"):
                body = "".join(self._sk_row(r) for r in sc.get("rows", []))
                cap = f'<div class="sk-cap">{e(sc["cap"])}</div>' if sc.get("cap") else ""
                out.append(f'<div class="skw"><div class="sk lock"><div class="sk-st">{e(sc.get("time", "10:30"))}</div>{body}</div>{cap}</div>')
                continue
            icon = f'<span class="sk-ic">{e(sc["icon"])}</span>' if sc.get("icon") else ""
            top = f'<div class="sk-top"><span class="sk-back">&larr;</span><b>{e(sc.get("title", ""))}</b>{icon}</div>' if sc.get("title") is not None else ""
            body = "".join(self._sk_row(r) for r in sc.get("rows", []))
            cap = f'<div class="sk-cap">{e(sc["cap"])}</div>' if sc.get("cap") else ""
            out.append(f'<div class="skw"><div class="sk">{top}<div class="sk-b">{body}</div></div>{cap}</div>')
        return f'<div class="skf">{"".join(out)}</div>'

    @staticmethod
    def _sk_row(r):
        t = r.get("t", "t")
        txt = e(r.get("text", ""))
        cls = "sk-r sk-" + t + (" new" if r.get("new") else "") + (" gone" if r.get("gone") else "")
        tone = r.get("tone", "")
        if t == "field":
            inner = f'<span class="sk-l">{e(r.get("label",""))}</span><span class="sk-v">{e(r.get("value",""))}</span>'
        elif t == "row":
            b = f'<span class="sk-badge {e(r.get("tone","info"))}">{e(r["badge"])}</span>' if r.get("badge") else ""
            sub = f'<small>{e(r["sub"])}</small>' if r.get("sub") else ""
            inner = f'<span class="sk-rt"><span>{txt}</span>{sub}</span>{b}<span class="sk-chev">&rsaquo;</span>'
        elif t == "push":
            inner = f'<span class="sk-app">{e(r.get("app","Wiom"))}</span><b>{e(r.get("title",""))}</b><span>{txt}</span>'
        elif t == "badge":
            inner = f'<span class="sk-badge {e(tone or "info")}">{txt}</span>'
        elif t == "img":
            inner = f'<span>{txt or "picture"}</span>'
        else:
            inner = txt
        tag = '<i class="sk-new">this option</i>' if r.get("new") and r.get("tag", True) else ""
        return f'<div class="{cls}{(" " + e(tone)) if tone and t in ("box","btn","t") else ""}">{inner}{tag}</div>'

    def visual(self, v, size="m"):
        if not v or v.get("kind") == "none":
            return ""
        if v.get("kind") == "sketch":
            return self.sketch(v)
        if v.get("kind") == "flow":
            body = self.flow(v.get("flow", []))
        else:
            body = '<div class="shots">' + "".join(self.screen(s, i, size=size) for i, s in enumerate(v.get("shots", []), 1)) + "</div>"
        if v.get("fix_shot"):
            body += f'<div class="fix"><div class="fixl">Do it like this</div>{self.screen(v["fix_shot"], cls="good", size="s")}</div>'
        return body

    def thumb(self, v):
        """The first picture of a visual, small, for the summary gallery."""
        if not v or v.get("kind") == "none":
            return ""
        if v.get("kind") == "flow":
            st = next((s for s in v.get("flow", []) if s.get("broken")), None)
            if st:
                return self.screen({"screen": st["screen"], "mark": st.get("mark")}, "!", size="s")
            miss = next((s for s in v.get("flow", []) if "missing" in s), None)
            return f'<div class="ph s gap"><span>Missing</span><p>{e(miss["missing"])}</p></div>' if miss else ""
        shots = v.get("shots", [])
        return self.screen(shots[0], 1, size="s") if shots else ""


CSS = """
.ph{margin:0;display:flex;flex-direction:column;gap:6px}.ph.m{width:min(250px,70vw)}.ph.s{width:136px}
.scr{position:relative;width:100%;background-size:100% 100%;border-radius:14px;border:1px solid #d9d2e3;box-shadow:0 2px 10px rgba(22,16,33,.10);overflow:hidden}
.ph.dev .scr{border:7px solid #1d1726;border-radius:26px;box-shadow:0 0 0 1px #3a3147,0 6px 18px rgba(22,16,33,.18)}.ph.s.dev .scr{border-width:5px;border-radius:18px}
.ph.wide.m{width:min(420px,80vw)}
.ph.good .scr{outline:3px solid #00804A;outline-offset:2px}
.mk{position:absolute;border:3px solid #E5004B;border-radius:8px;box-shadow:0 0 0 4px rgba(229,0,75,.18)}
.mk .num{position:absolute;top:-13px;left:-13px;width:24px;height:24px;border-radius:50%;background:#E5004B;color:#fff;font-size:13px;display:grid;place-items:center;font-weight:800}
.cap{font-size:13px;font-weight:700;color:#B00020;text-align:center}
.noimg,.gap{aspect-ratio:9/20;border:2px dashed #E5004B;border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:10px;color:#B00020;background:#FFF5F8}
.gap span{font-weight:800;text-transform:uppercase;font-size:12px;letter-spacing:.05em}.gap p{margin:6px 0 0;font-size:13px}
.shots{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-start}
.flow{display:flex;align-items:flex-start;gap:6px;overflow-x:auto;padding:14px 4px 6px}
.step{flex:none;display:flex;flex-direction:column;align-items:center;gap:4px}.step .sc{font-size:12.5px;color:#5c5470;text-align:center;max-width:150px}
.step.broken .scr{outline:3px solid #E5004B;outline-offset:2px}.step .note{font-size:12.5px;font-weight:700;color:#B00020;text-align:center;max-width:150px}
.arr{flex:none;align-self:center;margin-top:-30px;stroke:#7a6a92}.arr path{stroke:#7a6a92}.arr.bad path{stroke:#E5004B}
.skf{display:flex;align-items:flex-start;gap:6px;overflow-x:auto;padding:4px 2px 8px}
.skw{flex:none;display:flex;flex-direction:column;align-items:center;gap:4px}
.sk{flex:none;width:150px;min-height:270px;border:5px solid #1d1726;border-radius:20px;background:#fff;overflow:hidden;font-size:10.5px;line-height:1.3;color:#161021;display:flex;flex-direction:column}
.sk.lock{background:linear-gradient(#3b3350,#1d1726);color:#fff;padding:8px 6px;gap:6px}.sk-st{text-align:center;font-size:20px;font-weight:300;margin:6px 0}
.sk-top{display:flex;align-items:center;gap:6px;padding:7px 8px;border-bottom:1px solid #eee;font-size:11px}.sk-top b{flex:1;min-width:0}.sk-ic{border:1px solid #bbb;border-radius:50%;width:18px;height:18px;display:grid;place-items:center;font-size:9px}
.sk-b{padding:7px;display:flex;flex-direction:column;gap:6px;flex:1}
.sk-r{position:relative;border-radius:6px}.sk-h{font-size:13px;font-weight:800}.sk-t{color:#5c5470}
.sk-field{border:1px solid #cfc8da;border-radius:6px;padding:4px 6px;display:flex;flex-direction:column}.sk-l{font-size:9px;color:#7a6a92}.sk-v{font-weight:600}
.sk-row{display:flex;align-items:center;gap:4px;border-bottom:1px solid #eee;padding:5px 2px}.sk-rt{flex:1;display:flex;flex-direction:column;min-width:0}.sk-rt small{color:#7a6a92;font-size:9.5px}.sk-chev{color:#aaa}
.sk-badge{display:inline-block;font-size:9px;font-weight:700;border-radius:999px;padding:1px 6px;background:#ECE7FF;color:#4B2BB3;white-space:nowrap}.sk-badge.warn{background:#FEF6D8;color:#8A5A00}.sk-badge.good{background:#E3F6EC;color:#00804A}.sk-badge.bad{background:#FDE7EA;color:#B00020}
.sk-btn{background:#D9008D;color:#fff;text-align:center;font-weight:700;padding:6px;border-radius:8px;margin-top:auto}.sk-btn.secondary{background:#fff;color:#D9008D;border:1px solid #D9008D;margin-top:0}.sk-btn.disabled{background:#e7e1ee;color:#8b8398}
.sk-box{background:#ECE7FF;padding:5px 6px}.sk-box.warn{background:#FEF6D8}.sk-box.bad{background:#FDE7EA}.sk-box.good{background:#E3F6EC}
.sk-push{background:rgba(255,255,255,.92);color:#161021;padding:5px 6px;display:flex;flex-direction:column;border-radius:9px}.sk-app{font-size:8.5px;color:#7a6a92;text-transform:uppercase;letter-spacing:.04em}
.sk-img{border:1px dashed #cfc8da;color:#8b8398;text-align:center;padding:12px 4px}
.sk-r.new{outline:2px dashed #D9008D;outline-offset:2px}.sk-new{position:absolute;right:-2px;top:-9px;background:#D9008D;color:#fff;font-style:normal;font-size:8px;font-weight:700;border-radius:999px;padding:0 5px}
.sk-r.gone{opacity:.45;text-decoration:line-through}
.sk-cap{font-size:11.5px;color:#5c5470;text-align:center;max-width:150px}.sk-arr{flex:none;align-self:center;font-size:18px;color:#7a6a92;margin-top:-20px}
.fix{margin-top:12px;display:flex;align-items:center;gap:12px}.fixl{font-size:13px;font-weight:800;color:#00804A}
"""
