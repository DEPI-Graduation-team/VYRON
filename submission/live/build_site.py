"""Assemble the VYRON GitHub Pages site in submission/live/site/.

Usage (from the repo root):
  python submission/live/build_site.py <dashboard.html>

<dashboard.html> is the coach dashboard as served by n8n (saved after login).
Real clients are filtered out (only 2019000000xx demo phones are kept), then the
result is checked again; the script stops if anything non-demo is left.
"""
import json, os, re, shutil, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SITE = os.path.join(HERE, "site")
A = os.path.join(SITE, "assets")


def copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)


def check_demo_only(h):
    phones = set(re.findall(r'"phone":"?(\d{6,15})', h)) | set(re.findall(r'\["\d{4}-\d{2}-\d{2}","(\d{6,15})"', h))
    bad = sorted(p for p in phones if not p.startswith("2019000000"))
    real_rows = len(re.findall(r'"source":"REAL"', h))
    names = set(re.findall(r'"name":"([^"]+)"', h))
    bad_names = sorted(n for n in names if "(ديمو)" not in n)
    if bad or real_rows or bad_names:
        sys.exit(f"STOP: non-demo data found. phones={bad} real_rows={real_rows} names={bad_names}")
    print(f"demo check ok: {len(phones)} demo phones, {len(names)} demo names, 0 real rows")


BANNER = ('<div style="position:sticky;top:0;z-index:99;display:flex;justify-content:space-between;align-items:center;gap:12px;'
          'padding:8px 16px;background:#4ADE80;color:#000;font:600 14px/20px \'IBM Plex Sans Arabic\',\'Segoe UI\',sans-serif;direction:rtl">'
          '<span style="min-width:0">بيانات تجريبية · Demo data</span>'
          '<a href="../" style="color:#000;text-decoration:underline;white-space:nowrap">الرجوع لـ VYRON</a></div>')


def keep_demo(h):
    """Keep only demo clients in the ROWS and WORKOUTS arrays the dashboard embeds."""
    dec = json.JSONDecoder()
    for var, phone_of in (("ROWS", lambda r: str(r.get("phone", ""))), ("WORKOUTS", lambda r: str(r[1]))):
        key = f"const {var} = "
        i = h.index(key) + len(key)
        data, end = dec.raw_decode(h, i)
        demo = [r for r in data if phone_of(r).startswith("2019000000") and (var != "ROWS" or r.get("source") == "DEMO")]
        print(f"{var}: kept {len(demo)} of {len(data)}")
        h = h[:i] + json.dumps(demo, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + h[end:]
    return h


def build_dashboard(src):
    h = keep_demo(open(src, encoding="utf-8").read())
    check_demo_only(h)
    h = re.sub(r"<title>.*?</title>", "<title>VYRON · لوحة المدرب (بيانات تجريبية)</title>", h, count=1, flags=re.S)
    h = h.replace("</head>", '<link rel="icon" type="image/png" href="../assets/favicon.png">'
                  '<meta name="description" content="VYRON coach dashboard with demo data.">'
                  '<meta property="og:image" content="https://depi-graduation-team.github.io/VYRON/assets/vyron-og.jpg"></head>', 1)
    h = re.sub(r"(<body[^>]*>)", r"\1" + BANNER, h, count=1)
    old = "البيانات من تاب Daily في الشيت، وبتتحدث كل يوم الساعة 11:55 بالليل."
    if old not in h:
        sys.exit("STOP: dashboard footer text not found")
    h = h.replace(old, "دي نسخة عرض ببيانات تجريبية ثابتة. في النسخة الحقيقية البيانات بتيجي من تاب Daily وبتتحدث كل ليلة الساعة 11:55.")
    out = os.path.join(SITE, "dashboard", "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(h)
    print("dashboard ok", len(h) // 1024, "KB")


def build_day():
    h = open(os.path.join(ROOT, "docs", "mentor.html"), encoding="utf-8").read()
    for a, b in [("<title>VYRON للمنتور</title>", "<title>VYRON · يوم مع البوت</title>"),
                 ("قرارات ممكن المنتور يسأل عنها", "قرارات التصميم")]:
        if a not in h:
            sys.exit(f"STOP: text not found in mentor.html: {a}")
        h = h.replace(a, b)
    h = h.replace("</head>", '<link rel="icon" type="image/png" href="../assets/favicon.png"></head>', 1)
    if 'name="viewport"' not in h:  # the mentor page relied on the artifact wrapper for this
        h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">', 1)
        if 'name="viewport"' not in h:
            sys.exit("STOP: could not add the viewport tag to the day page")
    h = re.sub(r"(<div class=\"wrap\">)", r'\1<a href="../" style="color:var(--accent);text-decoration:none;font-weight:600">→ الرجوع لـ VYRON</a>', h, count=1)
    out = os.path.join(SITE, "day", "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(h)
    print("day ok")


def favicon():
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 127, 127), radius=28, fill=(0, 0, 0, 255))
    f = ImageFont.truetype(r"C:\Windows\Fonts\seguisb.ttf", 92)
    box = d.textbbox((0, 0), "V", font=f)
    d.text(((128 - (box[2] - box[0])) / 2 - box[0], (128 - (box[3] - box[1])) / 2 - box[1]), "V", font=f, fill=(74, 222, 128, 255))
    im.resize((64, 64), Image.LANCZOS).save(os.path.join(A, "favicon.png"))
    print("favicon ok")


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><link rel="icon" type="image/png" href="{base}assets/favicon.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap">
<style>*{{box-sizing:border-box;margin:0;padding:0}}body{{background:#000;color:#F2F2F2;font-family:Manrope,system-ui,sans-serif;min-height:100vh;display:grid;place-items:center;padding:24px}}
main{{max-width:680px;background:#181818;border:1px solid #272727;border-radius:16px;padding:40px}}
.logo{{font-weight:700;letter-spacing:.3em;font-size:16px;line-height:24px;color:#4ADE80}}h1{{font-size:30px;line-height:36px;font-weight:600;margin:16px 0 12px;text-wrap:balance}}
p{{font-size:16px;line-height:24px;color:#9B9B9B;margin-top:12px;text-wrap:pretty}}a.btn{{display:inline-block;margin-top:24px;background:#4ADE80;color:#000;padding:8px 12px;border-radius:12px;font-weight:600;text-decoration:none}}
a.btn:focus-visible{{outline:2px solid #4ADE80;outline-offset:4px}}</style></head>
<body><main><div class="logo">VYRON</div>{body}<a class="btn" href="{base}">Back to VYRON</a></main></body></html>"""


def pages():
    open(os.path.join(SITE, "privacy.html"), "w", encoding="utf-8").write(PAGE.format(
        title="VYRON · Privacy", base="./", body=
        "<h1>Privacy</h1><p>This site is a static showcase. It sets no cookies, has no forms and does not track visitors. "
        "Fonts, icons and the chart library load from Google Fonts, unpkg and cdnjs.</p>"
        "<p>All clients, names, phone numbers and measurements on this site are demo data. Real client data stays in the coach's "
        "private Google Sheet and Drive, and the dashboard that reads it is behind a login.</p>"))
    open(os.path.join(SITE, "404.html"), "w", encoding="utf-8").write(PAGE.format(
        title="VYRON · Page not found", base="/VYRON/", body=
        "<h1>This page does not exist</h1><p>The link may be old or mistyped. The dashboard, the demo and the docs are all one click away from the home page.</p>"))
    open(os.path.join(SITE, ".nojekyll"), "w").close()
    print("pages ok")


def assets():
    copy(os.path.join(ROOT, "assets", "brand", "vyron-og.jpg"), os.path.join(A, "vyron-og.jpg"))
    copy(os.path.join(ROOT, "dashboard", "screenshots", "all-clients.png"), os.path.join(A, "dashboard-all.png"))
    for f in ("1-architecture", "2-message-journey", "3-forms", "4-coach-journey", "6-data-map"):
        copy(os.path.join(ROOT, "assets", "diagrams", f + ".png"), os.path.join(A, "diagrams", f + ".png"))
    # Pre-sized images: browsers blur when they shrink a 3200px image to 300px in one step
    os.makedirs(os.path.join(A, "thumbs"), exist_ok=True)
    for f in ("2-message-journey", "3-forms", "4-coach-journey", "6-data-map"):
        im = Image.open(os.path.join(A, "diagrams", f + ".png")).convert("RGB")
        w = im.width
        im = im.crop((0, 0, w, min(im.height, w * 3 // 4)))  # top of the diagram, 4:3
        im.resize((720, 540), Image.LANCZOS).save(os.path.join(A, "thumbs", f + ".png"), optimize=True)
    arch = Image.open(os.path.join(A, "diagrams", "1-architecture.png")).convert("RGB")
    arch.resize((2240, round(arch.height * 2240 / arch.width)), Image.LANCZOS).save(
        os.path.join(A, "diagrams", "1-architecture-2240.png"), optimize=True)
    print("assets ok")


if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    build_dashboard(sys.argv[1])
    build_day()
    assets()
    favicon()
    pages()
