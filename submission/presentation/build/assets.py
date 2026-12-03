"""Build the images used in the deck: mock WhatsApp chats (demo data only),
the form screenshot crop and round team photos. Output: build/img/"""
import html, os, subprocess, tempfile
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "img")
os.makedirs(OUT, exist_ok=True)
CHROME = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
from urllib.parse import quote
OG = "file:///" + quote(os.path.join(ROOT, "assets", "brand", "vyron-og.jpg").replace("\\", "/"), safe="/:")

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:%(W)dpx;height:%(H)dpx;background:#0b141a;font-family:'Segoe UI',Tahoma,sans-serif;overflow:hidden}
.top{height:64px;background:#202c33;display:flex;align-items:center;gap:12px;padding:0 16px;direction:ltr}
.av{width:40px;height:40px;border-radius:50%%;background:#0B0C0B;color:#4ADE80;font-weight:800;font-size:11px;letter-spacing:1px;display:flex;align-items:center;justify-content:center}
.nm{color:#e9edef;font-size:17px;font-weight:600}.st{color:#8696a0;font-size:13px}
.chat{padding:14px 14px;display:flex;flex-direction:column;gap:7px;direction:rtl}
.b{max-width:80%%;padding:7px 10px 18px;border-radius:9px;color:#e9edef;font-size:15px;line-height:1.5;position:relative;white-space:pre-line;unicode-bidi:plaintext;text-align:start}
.b .t{position:absolute;bottom:3px;left:8px;font-size:11px;color:#8696a0;direction:ltr}
.out{background:#005c4b;align-self:flex-start}
.in{background:#202c33;align-self:flex-end}
.voice{display:flex;align-items:center;gap:8px;direction:ltr;white-space:normal;padding-bottom:18px;width:230px}
.voice i{display:inline-block;width:3px;border-radius:2px;background:#8fd3c2}
.play{width:0;height:0;border-left:12px solid #d1d7db;border-top:8px solid transparent;border-bottom:8px solid transparent}
.prev{display:block;margin:-2px -5px 6px;border-radius:6px;overflow:hidden;background:#111b21}
.prev img{width:100%%;display:block}.prev div{padding:6px 8px;font-size:13px;color:#e9edef;direction:rtl}.prev small{display:block;color:#8696a0;font-size:12px}
.lnk{color:#53bdeb;direction:ltr;unicode-bidi:isolate}
.day{align-self:center;background:#182229;color:#8696a0;font-size:12px;padding:4px 10px;border-radius:7px}
"""


def chat(name, title, status, items, W=420, H=860):
    parts = []
    for kind, text, time in items:
        if kind == "day":
            parts.append(f"<div class='day'>{html.escape(text)}</div>")
        elif kind == "voice":
            bars = "".join(f"<i style='height:{h}px'></i>" for h in (6, 14, 9, 18, 11, 7, 16, 10, 13, 6, 12, 8, 15, 9, 5))
            parts.append(f"<div class='b out voice'><span class='play'></span>{bars}<span style='color:#8696a0;font-size:12px'>{text}</span><span class='t'>{time}</span></div>")
        elif kind == "link":
            head, url = text
            parts.append(f"<div class='b in'>{html.escape(head)}<span class='prev'><img src='{OG}'><div>تسجيل التمرين<small>دوس وسجل تمرين النهارده</small></div></span><span class='lnk'>{html.escape(url)}</span><span class='t'>{time}</span></div>")
        else:
            parts.append(f"<div class='b {kind}'>{html.escape(text)}<span class='t'>{time}</span></div>")
    page = (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS % {'W': W, 'H': H}}</style></head><body>"
            f"<div class='top'><div class='av'>VYRON</div><div><div class='nm'>{html.escape(title)}</div><div class='st'>{html.escape(status)}</div></div></div>"
            f"<div class='chat'>{''.join(parts)}</div></body></html>")
    src = os.path.join(tempfile.gettempdir(), name + ".html")
    open(src, "w", encoding="utf-8").write(page)
    png = os.path.join(OUT, name + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--allow-file-access-from-files", f"--window-size={W},{H}", f"--screenshot={png}",
                    "file:///" + src.replace("\\", "/")], check=True, capture_output=True, timeout=60)
    # trim the empty chat background under the last message
    im = Image.open(png).convert("RGB")
    bg = im.getpixel((5, im.height - 5))
    last = im.height
    for y in range(im.height - 1, 0, -1):
        row = im.crop((0, y, im.width, y + 1)).getcolors(64) or []
        if any(c[1] != bg for c in row):
            last = y
            break
    im.crop((0, 0, im.width, min(im.height, last + 36))).save(png)
    print("chat", png, im.size)


# 1) Client chat: the features in one conversation (all demo data)
chat("chat-client", "VYRON", "online", [
    ("day", "النهارده", ""),
    ("out", "فطرت 2 بيض ورغيف عيش و200 جم فول", "9:12"),
    ("in", "سجلت فطارك يا أحمد ✅ الوجبة تمام.\nفاضلك النهارده 1,610 سعر و96 جم بروتين.", "9:12"),
    ("voice", "0:07", "2:40"),
    ("in", "سجلت الغدا: 150 جم فراخ و200 جم رز.\nناقصك 120 سعر؛ الناقص من خطتك: سلطة.", "2:41"),
    ("out", "ركبتي بتوجعني من امبارح", "6:05"),
    ("in", "سلامتك 🙏 سجلتها ملاحظة للكوتش، وهيشوفها في تقرير الليلة. لو الألم شديد ريّح وكلّم دكتور.", "6:05"),
    ("out", "خلصت تمريني", "8:30"),
    ("link", ("برافو عليك 💪 سجّل الأوزان والعدات من الفورم:", "…/link/vyron-workout"), "8:30"),
], H=900)

# 2) Coach: nightly report + 9 PM reminder example
chat("chat-report", "VYRON", "تقرير المدرب", [
    ("day", "الأربع", ""),
    ("in", "📋 تقرير النهارده\n3 من 12 محتاجين متابعة\n\n🚨 كريم: ركبته بتوجعه من امبارح\n⚠️ منى: سجلت وجبة واحدة · 💪 فاتها تمرينين\n⚠️ يوسف: 🍽️ أكل زيادة 18% عن خطته\n\n✅ الباقي ماشيين على الخطة", "11:55"),
], H=420)
chat("chat-reminder", "VYRON", "online", [
    ("day", "الأربع", ""),
    ("in", "مساء الخير يا أحمد 👋\n\n🍽️ لسه متسجلش: العشا. ابعتلي أكلت إيه.\n\n💪 فاضلك تمرين الأسبوع ده، والنهارده فرصتك.", "9:00"),
], H=300)

# 3) Coach summary on demand
chat("chat-summary", "VYRON", "ملخص عميل", [
    ("out", "01012345678", "10:02"),
    ("in", "📊 أحمد: الأسبوع ده (من السبت)\n\n🍽️ سجل 4 من 5 أيام، متوسط 1,980 من 2,100 سعر\n💪 التمرين: 2 من 3\n⚖️ الوزن: من 82.4 لـ 81.6 كجم (-0.8)\n📸 آخر 3 صور جاية في الرسايل اللي بعدها", "10:02"),
], H=360)

# 4) Form screenshot (the workout picker), cropped from a screenshot of the live form
src = r"C:\Users\mmm\AppData\Local\Temp\claude\86fe8e6372690ada\a096e21e-7f7a-4d6e-9d3c-095c58f850f1\images\2.png"
if os.path.exists(src):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    box = (int(w * 0.345), int(h * 0.125), int(w * 0.655), int(h * 0.635))
    im.crop(box).save(os.path.join(OUT, "form-workout.png"))
    print("form", im.size, box)

# 5) Round team photos with a ring
TEAM = os.path.join(HERE, "..", "team")
for f in sorted(os.listdir(TEAM)):
    if not f.endswith(".jpg"):
        continue
    S, K = 600, 2
    p = Image.open(os.path.join(TEAM, f)).convert("RGB").resize((S * K, S * K), Image.LANCZOS)
    mask = Image.new("L", (S * K, S * K), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, S * K - 1, S * K - 1), fill=255)
    out = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
    out.paste(p, (0, 0), mask)
    ring = ImageDraw.Draw(out)
    ring.ellipse((6, 6, S * K - 7, S * K - 7), outline="#0FAB7D", width=22)
    out.resize((S, S), Image.LANCZOS).save(os.path.join(OUT, "team-" + f.replace(".jpg", ".png")))
print("done")
