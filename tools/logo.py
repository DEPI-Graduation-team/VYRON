# VYRON logo: renders the link-preview image (1200x630) and a square logo (1024x1024)
# with headless Chrome, offline. Run: python tools/logo.py  (writes to assets/brand)
import os, subprocess
from PIL import Image

import tempfile
HERE = tempfile.mkdtemp(prefix='vyron-logo-')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'brand')
CHROME = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
GREEN, BG, FG, DIM = "#4ADE80", "#0B0C0B", "#F2F2F2", "#8F9692"

# The mark: a "V" that is also a chart line: it dips, then rises past where it started.
MARK = f"""<svg viewBox="0 0 120 100" width="{{w}}" height="{{h}}" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path d="M12 22 L52 84 L104 12" stroke="{GREEN}" stroke-width="13"/>
  <path d="M78 10 L106 10 L106 38" stroke="{GREEN}" stroke-width="13"/>
</svg>"""

def page(W, H, mark_w, word, tag, gap):
    mark = MARK.format(w=mark_w, h=mark_w * 100 / 120) if mark_w else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:{BG};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:{gap}px;
  font-family:'Segoe UI',Tahoma,sans-serif;overflow:hidden;
  background-image:radial-gradient(circle at 50% 50%, #13321F 0, {BG} {int(min(W, H) * .62)}px)}}
.w{{color:{FG};font-weight:800;font-size:{word}px;letter-spacing:.16em;margin-right:-.16em;line-height:1}}
.t{{color:{DIM};font-size:{tag}px;direction:rtl;line-height:1}}
.t b{{color:{GREEN};font-weight:600}}
</style></head><body>{mark}<div class="w">VYRON</div>{'<div class="t">مدربك معاك <b>على الواتساب</b></div>' if tag else ''}</body></html>"""

def render(name, W, H, html):
    src = os.path.join(HERE, name + ".html")
    open(src, "w", encoding="utf-8").write(html)
    png = os.path.join(OUT, name + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--window-size={W},{H}", f"--screenshot={png}", "file:///" + src.replace("\\", "/")],
                   check=True, capture_output=True, timeout=60)
    return png

# 1) Link preview (Open Graph): 1200x630, JPG under 300 KB so WhatsApp shows it.
png = render("vyron-og", 1200, 630, page(1200, 630, 0, 150, 36, 34))
Image.open(png).convert("RGB").save(png[:-4] + ".jpg", quality=88, optimize=True)
os.remove(png)

# 2) Square logo (bot profile picture, slides): 1024x1024.
render("vyron-logo", 1024, 1024, page(1024, 1024, 0, 165, 0, 0))

for f in ("vyron-og.jpg", "vyron-logo.png"):
    p = os.path.join(OUT, f)
    print(f, Image.open(p).size, os.path.getsize(p) // 1024, "KB")
