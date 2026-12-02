# Generates the VYRON diagrams as HTML, then renders PNGs with headless Chrome (offline).
import html, os, subprocess, sys

import tempfile
OUT_HTML = tempfile.mkdtemp(prefix='vyron-diagrams-')
# Usage: python tools/diagrams.py   (writes PNGs to assets/diagrams)
OUT_PNG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'diagrams')
CHROME = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"

KINDS = {
    #        fill      border    title
    "client": ("#E3F1EA", "#2E7D5B", "#1B4A36"),
    "coach":  ("#FDEBD5", "#C47A1E", "#5E3708"),
    "ask":    ("#FFF5D6", "#C9A227", "#5C470C"),
    "n8n":    ("#E8ECF7", "#4A5BA8", "#1F2A5C"),
    "ai":     ("#EEE4F7", "#7B4FAE", "#3E2266"),
    "stop":   ("#F7E1E1", "#B04A4A", "#6B1F1F"),
    "local":  ("#F1F1EE", "#7C7C78", "#222"),
    "data":   ("#FFFFFF", "#9A9A96", "#1A1A1A"),
}
LEG = {"client": "العميل", "coach": "المدرب", "ask": "سؤال", "n8n": "خطوة في n8n", "ai": "AI",
       "stop": "وقف", "local": "على اللابتوب", "data": "Google / بيانات"}
ARROW = "#7C857F"

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:%(W)dpx;height:%(H)dpx;background:#F8F8F4;font-family:'Segoe UI',Tahoma,sans-serif;position:relative;overflow:hidden;color:#1A1A1A}
.hd{position:absolute;right:40px;top:28px;text-align:right;direction:rtl}
.hd h1{font-size:40px;font-weight:700;color:#17211C}
.hd p{font-size:19px;color:#5B6660;margin-top:8px}
.node{position:absolute;border:2px solid;border-radius:14px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;direction:rtl;padding:6px 12px}
.node .t{font-size:20px;font-weight:700;line-height:1.3}
.node .s{font-size:15.5px;line-height:1.5;margin-top:5px;opacity:.9}
.node.chip{border-width:1.5px;border-radius:10px;padding:2px 8px}
.node.chip .t{font-size:16px}.node.chip .s{font-size:13.5px;margin-top:1px}
.grp{position:absolute;border-radius:18px}
.grp .gl{position:absolute;top:10px;right:18px;font-size:17px;font-weight:600;direction:rtl}
.lbl{position:absolute;transform:translate(-50%%,-50%%);background:#F8F8F4;padding:1px 8px;border-radius:8px;font-size:15px;direction:rtl;white-space:nowrap;color:#333}
.leg{position:absolute;right:40px;bottom:26px;display:flex;flex-direction:row-reverse;gap:30px;direction:rtl;font-size:16px;color:#333}
.leg span{display:flex;align-items:center;gap:8px}
.leg i{display:inline-block;width:22px;height:22px;border:2px solid;border-radius:6px}
svg{position:absolute;left:0;top:0}
.tl{position:absolute;font-size:16px;color:#444;transform:translateX(-50%%);white-space:nowrap}
"""


class D:
    def __init__(s, name, W, H, title, sub, legend):
        s.name, s.W, s.H, s.title, s.sub, s.legend = name, W, H, title, sub, legend
        s.nodes, s.edges, s.groups, s.extra, s.svgx = {}, [], [], [], []

    def n(s, id, x, y, w, h, kind, t, sub="", chip=False):
        s.nodes[id] = (x, y, w, h, kind, t, sub, chip)

    def g(s, x, y, w, h, label, fill=None, border="#9A9A96", dashed=True, lc="#444"):
        s.groups.append((x, y, w, h, label, fill, border, dashed, lc))

    def e(s, a, b, label=None, dashed=False, both=False, m=None, lp=None):
        s.edges.append((a, b, label, dashed, both, m, lp))

    def port(s, p):
        if isinstance(p[0], (int, float)):
            return p[0], p[1], None
        id, side = p[0], p[1]
        f = p[2] if len(p) > 2 else 0.5
        x, y, w, h = s.nodes[id][:4]
        return {"top": (x + w * f, y), "bottom": (x + w * f, y + h),
                "left": (x, y + h * f), "right": (x + w, y + h * f)}[side] + (side,)

    def route(s, a, b, m):
        ax, ay, sa = s.port(a)
        bx, by, sb = s.port(b)
        V = ("top", "bottom")
        if sa in V and (sb in V or sb is None) and abs(ax - bx) > 0.5:
            my = m if m is not None else (ay + by) / 2
            return [(ax, ay), (ax, my), (bx, my), (bx, by)]
        if sa in V and sb not in V and sb is not None:
            return [(ax, ay), (ax, by), (bx, by)]
        if sa not in V and sb in V:
            return [(ax, ay), (bx, ay), (bx, by)]
        if sa not in V and abs(ay - by) > 0.5:
            mx = m if m is not None else (ax + bx) / 2
            return [(ax, ay), (mx, ay), (mx, by), (bx, by)]
        return [(ax, ay), (bx, by)]

    def render(s):
        o = [f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS % {'W': s.W, 'H': s.H}}</style></head><body>"]
        for x, y, w, h, label, fill, border, dashed, lc in s.groups:
            st = f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:2px {'dashed' if dashed else 'solid'} {border};background:{fill or 'transparent'}"
            o.append(f"<div class='grp' style='{st}'><div class='gl' style='color:{lc}'>{html.escape(label)}</div></div>")
        svg = [f"<svg width='{s.W}' height='{s.H}'><defs><marker id='ah' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'><path d='M0,0 L10,5 L0,10 z' fill='{ARROW}'/></marker></defs>"]
        labels = []
        for a, b, label, dashed, both, m, lp in s.edges:
            pts = s.route(a, b, m)
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            svg.append(f"<path d='{d}' fill='none' stroke='{ARROW}' stroke-width='2.4' {'stroke-dasharray=\"7 6\"' if dashed else ''} marker-end='url(#ah)' {'marker-start=\"url(#ah)\"' if both else ''}/>")
            if label:
                if lp is None:
                    segs = sorted(zip(pts, pts[1:]), key=lambda q: -abs(q[0][0] - q[1][0]) - abs(q[0][1] - q[1][1]))
                    (x1, y1), (x2, y2) = segs[0]
                    lp = ((x1 + x2) / 2, (y1 + y2) / 2)
                labels.append(f"<div class='lbl' style='left:{lp[0]}px;top:{lp[1]}px'>{html.escape(label)}</div>")
        svg += s.svgx
        svg.append("</svg>")
        o += svg
        for id, (x, y, w, h, kind, t, sub, chip) in s.nodes.items():
            fill, border, tc = KINDS[kind]
            subh = "<br>".join(html.escape(l) for l in sub.split("\n")) if sub else ""
            o.append(f"<div class='node{' chip' if chip else ''}' style='left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{fill};border-color:{border}'>"
                     f"<div class='t' style='color:{tc}'>{html.escape(t)}</div>{f'<div class=s style=color:{tc}>{subh}</div>' if subh else ''}</div>")
        o += labels
        o += s.extra
        o.append(f"<div class='hd'><h1>{html.escape(s.title)}</h1><p>{html.escape(s.sub)}</p></div>")
        if s.legend:
            o.append("<div class='leg'>" + "".join(
                f"<span><i style='background:{KINDS[k][0]};border-color:{KINDS[k][1]}'></i>{LEG.get(k, k) if isinstance(k, str) and lab is None else lab}</span>"
                for k, lab in s.legend) + "</div>")
        o.append("</body></html>")
        path = os.path.join(OUT_HTML, s.name + ".html")
        open(path, "w", encoding="utf-8").write("".join(o))
        png = os.path.join(OUT_PNG, s.name + ".png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size={s.W},{s.H}", f"--screenshot={png}", "file:///" + path.replace("\\", "/")],
                       check=True, capture_output=True, timeout=60)
        print("ok", png)


def L(*ks):
    return [(k, None) for k in ks]


# ---------------- 1. Architecture ----------------
d = D("1-architecture", 1600, 1060, "VYRON · مكونات النظام",
      "كل حاجة شغالة على اللابتوب جوه Docker، وGoogle بتشيل البيانات والصور، والـAI بيتنده عليه من برا",
      L("client", "coach", "local", "n8n", "data", "ai"))
d.g(500, 150, 640, 837, "Docker Desktop · اللابتوب", border="#9A9A96", lc="#555")
d.n("evo", 540, 200, 560, 90, "local", "Evolution API", "بوابة الواتساب: بتستقبل الرسايل وتبعت الردود")
d.n("n8n", 540, 330, 560, 522, "n8n", "", "")
d.extra.append("<div style='position:absolute;left:540px;top:342px;width:560px;text-align:center;direction:rtl'><div style='font-size:22px;font-weight:700;color:#1F2A5C'>n8n</div><div style='font-size:16px;color:#1F2A5C'>المخ: 14 workflow + AI Agent</div></div>")
chips = [("Main", "كل رسالة + الـAI Agent"), ("WhatsApp input", "فويس وصورة ← نص"),
         ("Buffer 15s", "يجمع الرسايل ورا بعض"), ("log_food · save_note", "أدوات الـAI"),
         ("Workout form", "فورم التمرين"), ("Measure form", "القياسات + الكارت"),
         ("Clients 9PM", "التذكير"), ("Coach report 11:55PM", "تقرير المدرب + Daily"),
         ("Coach summary", "ملخص عميل"), ("Dashboard", "صفحة المدرب"),
         ("VYRON Error Alert", "لو حاجة وقعت"), ("VYRON public pages", "صفحات Google"),
         ("VYRON links", "صفحة لينك الفورم وصورته")]
for i, (t, sb) in enumerate(chips):
    col, row = i % 2, i // 2
    d.n(f"c{i}", 830 - col * 270, 408 + row * 62, 250, 54, "data", t, sb, chip=True)
d.n("ngrok", 540, 882, 560, 80, "local", "ngrok", "بيدّي الفورمز لينك عام على النت")
d.n("sheets", 50, 170, 380, 96, "data", "Google Sheets", "قاعدة البيانات + شاشة المدرب")
d.n("drive", 50, 290, 380, 96, "data", "Google Drive", "صور التقدم + صورة معاينة اللينك")
d.n("llm", 50, 440, 380, 96, "ai", "OpenRouter · LLM", "موديل الـAI Agent اللي بيرد على العميل")
d.n("paid", 50, 560, 380, 96, "ai", "OpenRouter · تفريغ ووصف", "تفريغ كل فويس + وصف الصور لو Gemini وقع")
d.n("gem", 50, 680, 380, 96, "ai", "Gemini", "وصف الصور (مجاناً)")
d.n("cl", 1180, 200, 380, 90, "client", "العميل", "واتساب: نص، فويس، صورة")
d.n("co", 1180, 330, 380, 90, "coach", "المدرب", "واتساب: تقرير الليلة + يبعت رقم عميل")
d.n("cod", 1180, 560, 380, 90, "coach", "المدرب على اللابتوب", "الداشبورد (localhost)")
d.n("clb", 1180, 877, 380, 90, "client", "العميل في المتصفح", "فورم التمرين والقياسات")
d.e(("cl", "left", .5), ("evo", "right", .5), both=True)
d.e(("co", "left", .5), ("evo", "right", .78), both=True, m=1140)
d.e(("evo", "bottom"), ("n8n", "top"), both=True)
d.e(("cod", "left"), ("n8n", "right", .65))
d.e(("clb", "left"), ("ngrok", "right"))
d.e(("ngrok", "top"), ("n8n", "bottom"))
for t in ("sheets", "drive", "llm", "paid", "gem"):
    d.e(("n8n", "left", .5), (t, "right"), m=485)
d.render()

# ---------------- 2. Message journey ----------------
d = D("2-message-journey", 1600, 1580, "رحلة رسالة العميل",
      "workflow اسمه Main: من أول ما الرسالة توصل لحد ما الرد يرجع",
      L("client", "coach", "ask", "n8n", "ai", "stop"))
X, Wc = 620, 360
seq = [("in", 84, "client", "رسالة واتساب", "Evolution API Trigger"),
       ("flt", 84, "n8n", "Filter", "يشيل الجروبات ورسايل البوت نفسه"),
       ("coach", 84, "ask", "رقم المدرب؟", "\u2066Coach?\u2069"),
       ("known", 84, "ask", "موجود في Clients؟", "Get our clients"),
       ("wi", 120, "n8n", "WhatsApp input", "نص ← زي ما هو\nصورة ← Gemini، ولو وقع موديل تاني\nفويس ← OpenRouter يفرّغه"),
       ("buf", 84, "n8n", "Buffer 15s", "يجمع الرسايل المتتالية في رسالة واحدة"),
       ("ctx", 110, "data", "سياق العميل", "خطة النهارده من MealPlan · قايمة Foods\nحساب النهارده: اللي اتاكل واللي فاضل"),
       ("ag", 100, "ai", "AI Agent", "يفهم أكل إيه وكام\nيسأل لو الكمية مش واضحة"),
       ("rep", 84, "n8n", "Reply", "يحط لينك فورم التمرين أو القياسات"),
       ("out", 84, "client", "Send WhatsApp", "الرد يوصل للعميل")]
y = 170
for i, (id, h, k, t, sb) in enumerate(seq):
    d.n(id, X, y, Wc, h, k, t, sb)
    if i:
        prev = seq[i - 1][0]
        lab = {"known": "لأ", "wi": "أيوه"}.get(id)
        d.e((prev, "bottom"), (id, "top"), label=lab, lp=(X + Wc / 2 + 36, y - 22) if lab else None)
    y += h + 46
d.n("cs", 1040, d.nodes["coach"][1] - 10, 380, 104, "coach", "Coach summary", "ملخص الأسبوع + آخر 3 صور")
d.n("co2", 1040, d.nodes["known"][1] + 30, 380, 110, "coach", "ردود تانية للمدرب", "كلام مش رقم: رسالة تعليمات\nرقم مش في الشيت: «مش في العملاء»")
d.e(("coach", "right"), ("cs", "left"), label="أيوه")
d.e(("cs", "bottom"), ("co2", "top"))
d.n("no", 190, d.nodes["known"][1], 340, 84, "stop", "مفيش رد", "أي رقم برا الشيت بيتجاهل")
d.e(("known", "left"), ("no", "right"), label="لأ")
ay = d.nodes["ag"][1]
d.n("llm", 40, ay - 205, 380, 72, "ai", "OpenRouter model", "الموديل اللي بيفكر")
d.n("mem", 40, ay - 118, 380, 72, "local", "Memory", "آخر 10 رسايل لكل رقم")
d.n("lf", 40, ay - 26, 380, 150, "n8n", "log_food · tool", "يحسب السعرات من Foods بالكود\nيقارن بالوجبة في الخطة (±10%)\nيكتب في FoodLog وNotes\nيرجّع: تمام / ناقص / زيادة + الباقي من اليوم")
d.n("sn", 40, ay + 145, 380, 120, "n8n", "save_note · tool", "ملاحظة للمدرب في Notes\n🔴 ألم · 🟡 عزومة أو سؤال أو أكلة ناقصة")
d.e(("llm", "right"), ("ag", "left", .2), dashed=True, m=575)
d.e(("mem", "right"), ("ag", "left", .4), dashed=True, m=555)
d.e(("ag", "left", .6), ("lf", "right", (60+26)/150), dashed=True)
d.e(("ag", "left", .8), ("sn", "right"), dashed=True, m=515)
d.extra.append(f"<div class='lbl' style='left:470px;top:{ay+300}px;color:#3E2266;font-size:15px;line-height:1.5;text-align:center'>الـAI بيطلب الحساب من الأداة<br>ومبيحسبش سعرات بنفسه</div>")
d.render()

# ---------------- 3. Forms ----------------
d = D("3-forms", 1600, 1500, "الفورمز: التمرين والقياسات",
      "العميل بيفتح اللينك اللي البوت بعته، والفورم بيكتب في الشيت على طول",
      L("client", "ask", "n8n", "data", "stop"))
d.svgx.append(f"<line x1='700' y1='150' x2='700' y2='1400' stroke='#D6D6D0' stroke-width='2'/>")
for x, t in ((1350, "فورم التمرين"), (620, "فورم القياسات")):
    d.extra.append(f"<div style='position:absolute;left:{x - 300}px;top:150px;width:300px;text-align:right;direction:rtl;font-size:20px;font-weight:700;color:#1F2A5C'>{t}</div>")

def column(prefix, X, W, SX, SW, items, gap):
    y = 200
    for i, (id, h, k, t, sb, stop) in enumerate(items):
        nid = prefix + id
        d.n(nid, X, y, W, h, k, t, sb)
        if i:
            prev = prefix + items[i - 1][0]
            lab = "لأ" if items[i - 1][5] and items[i - 1][5][0] == "yes" else ("أيوه" if items[i - 1][5] else None)
            if items[i - 1][3] == "فيه صورة؟":
                lab = "أيوه"
            d.e((prev, "bottom"), (nid, "top"), label=lab, lp=(X + W / 2 + 34, y - gap / 2) if lab else None)
        if stop:
            when, st, ssb = stop
            sid = nid + "_stop"
            d.n(sid, SX, y + (h - 70) / 2, SW, 70, "stop" if st != "اتسجل ✅" else "client", st, ssb)
            d.e((nid, "left"), (sid, "right"), label="أيوه" if when == "yes" else "لأ")
        y += h + gap

W_ITEMS = [
    ("1", 76, "client", "لينك من البوت", "بيفتح صفحة VYRON وبيروح للفورم", None),
    ("2", 76, "ask", "العميل موجود؟", "في تاب Clients", ("no", "اللينك مش شغال", "")),
    ("3", 76, "ask", "عنده تمارين؟", "في تاب WorkoutPlan", ("no", "لسه مفيش تمارين", "")),
    ("4", 76, "n8n", "يختار تمرين النهارده", "✅ جنب اللي اتعمل الأسبوع ده", None),
    ("5", 76, "ask", "التمرين ده اتسجل النهارده؟", "", ("yes", "متسجل قبل كده", "")),
    ("6", 96, "n8n", "صفحة لكل تمرين", "رينج العدات + فيديو الشرح\nوزن وعدات لكل مجموعة", None),
    ("7", 86, "n8n", "صفحة مراجعة", "بتنبّه لو فيه خانة فاضية\nوتقدر ترجع لأي تمرين", None),
    ("8", 86, "ask", "لسه متسجلش؟", "ولينك عمره أقل من يوم", ("no", "مسجلناش التمرين", "")),
    ("9", 76, "data", "WorkoutLog", "صف لكل مجموعة", None),
    ("10", 76, "client", "اتسجل التمرين ✅", "", None),
]
column("w", 980, 380, 730, 220, W_ITEMS, 40)
d.e(("w7", "right", .5), ("w6", "right", .5), dashed=True, m=1395, label="تعديل", lp=(1395, d.nodes["w7"][1] - 20))

M_ITEMS = [
    ("1", 76, "client", "لينك من البوت", "بيفتح صفحة VYRON وبيروح للفورم", None),
    ("2", 76, "ask", "العميل موجود؟", "في تاب Clients", ("no", "اللينك مش شغال", "")),
    ("3", 76, "ask", "سجّل النهارده قبل كده؟", "مرة واحدة في اليوم", ("yes", "متسجل قبل كده", "")),
    ("4", 106, "n8n", "صفحة القياسات", "الوزن إجباري\nالوسط والصدر والدراع والفخد اختياري\nصورة من قدام اختيارية", None),
    ("5", 66, "ask", "فيه صورة؟", "", None),
    ("6", 70, "data", "رفع الصورة على Drive", "فولدر خاص · photo_no يزيد", None),
    ("7", 86, "ask", "لسه متسجلش؟", "ولينك عمره أقل من يوم", ("no", "مسجلناش المقاسات", "")),
    ("8", 70, "data", "Measurements", "صف فيه القياسات ولينك الصورة", None),
    ("9", 76, "ask", "فيه صورة قديمة نقارن بيها؟", "", ("no", "اتسجل ✅", "أول صورة أو من غير صورة")),
    ("10", 96, "n8n", "كارت قبل وبعد", "Edit Image: يلف الصورة صح ويقصّها\nأول صورة جنب آخر صورة + فرق الوزن", None),
    ("11", 70, "client", "الكارت يوصل للعميل", "على الواتساب", None),
]
column("m", 250, 380, 20, 210, M_ITEMS, 34)
d.e(("m5", "right", .5), ("m7", "right", .3), m=665, label="لأ", lp=(665, d.nodes["m6"][1] + 35))
d.render()

# ---------------- 5. Daily cycle ----------------
d = D("5-daily-cycle", 1700, 1090, "يوم كامل مع VYRON",
      "مين بيعمل إيه وإمتى. الأسبوع بيبدأ السبت وبيخلص الجمعة",
      [])
lanes = [(150, "العميل", "#F1F7F3", "#BFD9CB", "#1B4A36"), (410, "البوت لوحده", "#F3F4F9", "#C9CFE6", "#1F2A5C"),
         (670, "المدرب", "#FCF5EC", "#EBCFA8", "#5E3708")]
for ly, lab, f, b, c in lanes:
    d.g(30, ly, 1640, 240, lab, fill=f, border=b, dashed=False, lc=c)
cx = [1440, 1130, 840, 550, 250]
bw = 270
def at(i, w=bw): return cx[i] - w / 2
d.n("meal", at(0), 185, bw, 130, "client", "يسجل وجباته", "نص أو فويس أو صورة\nالرد: تمام / ناقصك كذا / زيادة")
d.n("wo", at(1), 185, bw, 130, "client", "خلص تمرينه", "لينك فورم التمرين\n← WorkoutLog")
d.n("me", at(2), 185, bw, 130, "client", "الجمعة: القياسات", "فورم الوزن والصورة\n← كارت قبل وبعد")
d.n("note", at(0), 440, bw, 170, "n8n", "ملاحظة للمدرب", "ألم، عزومة، سؤال،\nأو أكلة مش في Foods\n← Notes")
d.n("p9", at(3), 440, bw, 130, "n8n", "تذكير 9 بالليل", "بس لو فيه وجبة ناقصة،\nأو تمرين متأخر، أو وزن الجمعة")
d.n("rp", at(4), 440, bw + 20, 170, "n8n", "تقرير 11:55 بالليل", "يراجع يوم كل عميل\nفيه الملاحظات و⚠️\nويكتب صف في Daily")
d.n("cs", at(1, 300), 715, 300, 130, "coach", "أي وقت: يبعت رقم عميل", "ملخص الأسبوع (من السبت)\n+ آخر 3 صور")
d.n("db", at(3), 715, bw, 130, "coach", "أي وقت: الداشبورد", "كل العملاء أو عميل واحد\nمن بيانات Daily")
d.n("cr", at(4), 715, bw + 20, 130, "coach", "تقرير واحد", "اللي محتاجين اهتمام الأول\n+ ملاحظات النهارده")
d.e(("meal", "bottom"), ("note", "top"), dashed=True, label="لو فيه حاجة للمدرب")
d.e(("note", "left", .9), ("rp", "right", .9), dashed=True, label="تظهر في التقرير", lp=(1000, 593))
d.e(("p9", "top"), (cx[3], 335), label="رسالة للعميل", lp=(cx[3], 398))
d.e(("rp", "bottom", .35), ("cr", "top", .35))
d.e(("rp", "bottom", .8), ("db", "top", .5), dashed=True, m=660, label="صف في Daily", lp=(440, 660))
d.svgx.append(f"<line x1='1590' y1='980' x2='110' y2='980' stroke='{ARROW}' stroke-width='2.4' marker-end='url(#ah)'/>")
for i, t in enumerate(["الصبح والضهر", "العصر", "بالليل", "9:00 PM", "11:55 PM"]):
    d.svgx.append(f"<circle cx='{cx[i]}' cy='980' r='6' fill='{ARROW}'/>")
    d.extra.append(f"<div class='tl' style='left:{cx[i]}px;top:1000px'>{t}</div>")
d.render()

# ---------------- 4. Coach journey ----------------
d = D("4-coach-journey", 1600, 1110, "رحلة المدرب",
      "يجهّز العميل مرة واحدة في الشيت، وبعد كده البوت بيتابع وهو بيقرا التقرير ويتدخل وقت اللزوم",
      L("client", "coach", "ask", "n8n", "local"))
d.g(30, 140, 1540, 150, "عميل جديد: مرة واحدة", border="#EBCFA8", lc="#5E3708")
row1 = [("s1", "1. Clients", "الرقم والاسم وسعرات اليوم"), ("s2", "2. MealPlan", "الوجبات والكميات"),
        ("s3", "3. WorkoutPlan", "التمارين والعدات والفيديو")]
for i, (id, t, sb) in enumerate(row1):
    d.n(id, 1220 - i * 380, 180, 320, 90, "coach", t, sb)
d.n("s4", 80, 180, 320, 90, "client", "العميل يبدأ يكلم البوت", "ويبعتله دليل العميل")
d.e(("s1", "left"), ("s2", "right")); d.e(("s2", "left"), ("s3", "right")); d.e(("s3", "left"), ("s4", "right"))
d.n("rp", 880, 360, 420, 96, "n8n", "كل ليلة 11:55: التقرير", "على الواتساب")
d.n("db", 160, 360, 420, 96, "coach", "الداشبورد", "وقت ما يحب")
d.e(("s4", "bottom", .3), ("db", "top", .3), dashed=True)
d.e(("s4", "bottom", .7), ("rp", "top", .5), dashed=True, m=325)
d.n("q", 880, 510, 420, 90, "ask", "فيه ⚠️ أو 🚨 أو ملاحظة؟")
d.e(("rp", "bottom"), ("q", "top"))
d.n("ok", 1360, 510, 210, 90, "local", "خلاص لحد بكره")
d.e(("q", "right", .25), ("ok", "left", .25), label="لأ")
d.n("sum", 880, 660, 420, 96, "coach", "يبعت رقم العميل للبوت", "يجيله ملخص الأسبوع + آخر 3 صور")
d.e(("q", "bottom", .4), ("sum", "top", .4), label="أيوه", lp=(1090, 630))
d.n("food", 1360, 660, 210, 96, "coach", "يضيف الأكلة", "في Foods")
d.e(("q", "right", .8), ("food", "left"), m=1330, label="أكلة ناقصة", lp=(1330, 655))
d.n("all", 160, 500, 420, 90, "coach", "كل العملاء", "مين بيبعد عن الخطة")
d.n("one", 160, 640, 420, 110, "coach", "عميل واحد", "الوزن والأكل وحالة كل تمرين\n📈 ⏫ ➖ 📉")
d.n("up", 160, 800, 420, 80, "ask", "⏫ جاهز يزوّد الوزن؟")
d.e(("db", "bottom"), ("all", "top")); d.e(("all", "bottom"), ("one", "top")); d.e(("one", "bottom"), ("up", "top"))
d.n("act", 560, 940, 480, 96, "coach", "يكلم العميل بنفسه", "أو يعدّل خطته في الشيت")
d.e(("sum", "bottom"), ("act", "top", .75), m=900)
d.e(("up", "bottom"), ("act", "top", .25), label="أيوه", m=910, lp=(470, 910))
d.render()

# ---------------- 6. Data map (table) ----------------
rows = [("h", "coach", "المدرب بيكتبها"),
        ("Clients", "phone · name · daily_calories · start_date · plan_kcal_auto · days_per_week", "المدرب", "كل الـworkflows (عشان يعرف مين عميل)"),
        ("Foods", "food · unit · kcal_per_unit · protein_g · carbs_g · fat_g", "المدرب", "log_food · Main · التقرير · الملخص"),
        ("MealPlan", "phone · meal_no · meal_name · food · qty · kcal_auto", "المدرب", "log_food · Main · التذكير · التقرير · الملخص"),
        ("WorkoutPlan", "phone · workout · exercise · sets · reps_min · reps_max · video_link", "المدرب", "فورم التمرين · التذكير · التقرير · الملخص"),
        ("h", "client", "البوت بيكتبها"),
        ("FoodLog", "date · phone · meal_no · food · qty · kcal · protein_g · carbs_g · fat_g · type · note", "log_food", "Main · التذكير · التقرير · الملخص"),
        ("WorkoutLog", "date · phone · exercise · set_no · reps · weight_kg · workout · note", "فورم التمرين", "فورم التمرين · التذكير · التقرير · الملخص · الداشبورد"),
        ("Measurements", "phone · photo_no · date · weight_kg · waist/chest/arm/thigh · photo_link", "فورم القياسات", "فورم القياسات · التذكير · التقرير · الملخص"),
        ("Notes", "date · phone · type · note · level", "save_note · log_food · التقرير", "التقرير · الملخص · المدرب"),
        ("Daily", "date · phone · name · source · kcal · protein · meals · workout_done · weight_kg · attention", "التقرير (11:55)", "الداشبورد"),
        ("h", "n8n", "للعرض"),
        ("ClientView", None, "معادلة FILTER", "المدرب")]
cols = {"coach": KINDS["coach"], "client": KINDS["client"], "n8n": KINDS["n8n"]}
t = ["<table>", "<tr class='th'><td>التاب</td><td>أهم الأعمدة</td><td>مين بيكتب</td><td>مين بيقرا</td></tr>"]
cur = None
for r in rows:
    if r[0] == "h":
        cur = cols[r[1]]
        t.append(f"<tr class='sec' style='background:{cur[0]};color:{cur[2]};border-top:2px solid {cur[1]}'><td colspan=4>{r[2]}</td></tr>")
    else:
        name, colsx, w, rd = r
        c2 = "<span class='mono'>" + html.escape(colsx) + "</span>" if colsx else "المدرب يختار عميل من قايمة ويشوف كل بياناته"
        t.append(f"<tr><td class='tab' style='border-right:6px solid {cur[1]}'>{name}</td><td dir='ltr' style='text-align:left'>{c2}</td><td>{w}</td><td>{rd}</td></tr>")
t.append("</table>")
d = D("6-data-map", 1700, 1000, "الشيت: كل البيانات في ملف واحد",
      "Google Sheet واحد فيه جداول مشتركة. كل صف فيه رقم العميل (phone)، فإضافة عميل جديد بتبقى صف واحد في Clients", [])
d.extra.append("""<style>
table{position:absolute;left:40px;right:40px;top:150px;width:1620px;border-collapse:separate;border-spacing:0;direction:rtl;background:#fff;border:1.5px solid #CFCFC9;border-radius:16px;overflow:hidden;font-size:17px}
td{padding:12px 18px;border-bottom:1px solid #E6E6E1;vertical-align:middle}
.th td{background:#EEEFEA;color:#444;font-weight:600;padding:14px 18px}
.sec td{font-weight:700;font-size:17.5px;padding:10px 18px}
.tab{font-family:Consolas,monospace;font-weight:700;font-size:18px;width:170px}
.mono{font-family:Consolas,monospace;color:#3A4A8A;font-size:15.5px;line-height:1.6}
.foot{position:absolute;right:40px;top:915px;direction:rtl;font-size:17px;color:#444}
</style>""" + "".join(t) + "<div class='foot'><b>الصور</b> مش في الشيت: بتتحفظ في Google Drive، ولينكها في Measurements.photo_link &nbsp;&nbsp;·&nbsp;&nbsp; <b>السعرات</b> بتتحسب من Foods بالكود، مش بالـAI</div>")
d.render()
