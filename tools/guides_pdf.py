"""Render the guides in docs/ to RTL PDFs (A4) with headless Chrome, offline.

Run from the repo root:  python tools/guides_pdf.py
Output: docs/pdf/COACH_GUIDE.pdf, CLIENT_GUIDE.pdf, USER_FLOW.pdf
Covers the Markdown the guides use: headings, paragraphs, lists (nested), tables,
blockquotes, fenced code, hr, **bold**, `code`, ~~strike~~ and [links](url).
"""
import html, os, re, subprocess, tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CHROME = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
GUIDES = [("COACH_GUIDE", "دليل المدرب"), ("CLIENT_GUIDE", "دليل العميل"), ("USER_FLOW", "الـUser Flow والـArchitecture")]
DIAGRAMS = [("1-architecture", "مكونات النظام"), ("2-message-journey", "رحلة رسالة العميل"), ("3-forms", "الفورمز"),
            ("4-coach-journey", "رحلة المدرب"), ("5-daily-cycle", "يوم كامل"), ("6-data-map", "الشيت")]

CSS = """
@page { size: A4; margin: 16mm 15mm 18mm 15mm;
  @bottom-center { content: "صفحة " counter(page) " من " counter(pages); font: 9pt 'Segoe UI', Tahoma, sans-serif; color: #8a8780; } }
* { box-sizing: border-box; }
html { direction: rtl; }
body { margin: 0; font-family: 'Segoe UI', Tahoma, sans-serif; font-size: 11pt; line-height: 1.75; color: #1f1e1d; background: #fff;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.brand { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid #4ADE80; padding-bottom: 6px; margin-bottom: 18px; }
.brand b { direction: ltr; letter-spacing: .3em; font-size: 11pt; color: #15803d; }
.brand span { color: #6b6a65; font-size: 9.5pt; }
h1 { font-size: 21pt; line-height: 1.35; margin: 0 0 14px; }
h2 { font-size: 15pt; margin: 26px 0 8px; padding-bottom: 4px; border-bottom: 1px solid #e8e6dc; break-after: avoid; }
h3 { font-size: 12.5pt; margin: 18px 0 6px; break-after: avoid; }
p { margin: 0 0 10px; }
ul, ol { margin: 0 0 10px; padding-right: 22px; padding-left: 0; }
li { margin: 3px 0; }
li > ul, li > ol { margin: 3px 0 0; }
a { color: #1d4ed8; text-decoration: none; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 9.5pt; background: #f0eee6; color: #2b2a27; border: 1px solid #e3e0d5;
  border-radius: 5px; padding: 0 5px; direction: ltr; unicode-bidi: isolate; white-space: nowrap; }
pre { direction: ltr; text-align: left; background: #f5f4ef; border: 1px solid #e3e0d5; border-radius: 8px; padding: 10px 14px;
  margin: 0 0 12px; white-space: pre-wrap; word-break: break-all; break-inside: avoid; }
code.ar { font-family: 'Segoe UI', Tahoma, sans-serif; font-size: 10pt; direction: rtl; white-space: normal; }
pre code { background: none; border: 0; padding: 0; white-space: pre-wrap; font-size: 9.5pt; }
blockquote { margin: 0 0 12px; padding: 8px 14px; border-right: 4px solid #4ADE80; background: #f3faf5; border-radius: 6px; color: #2f3b33; }
blockquote p:last-child { margin-bottom: 0; }
table { width: 100%; border-collapse: collapse; margin: 0 0 14px; font-size: 10pt; break-inside: auto; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th, td { border: 1px solid #e0ddd2; padding: 6px 9px; text-align: right; vertical-align: top; }
th { background: #f5f4ef; font-weight: 600; }
hr { border: 0; border-top: 1px solid #e8e6dc; margin: 20px 0; }
del { color: #8a8780; }
.fig { break-before: page; text-align: center; }
.fig h2 { text-align: right; }
.fig img { max-width: 100%; max-height: 235mm; border: 1px solid #e8e6dc; border-radius: 6px; }
"""


def inline(t):
    t = html.escape(t, quote=False)
    codes = []
    t = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\x00{len(codes) - 1}\x00", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"~~(.+?)~~", r"<del>\1</del>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    def code(c):  # Arabic code spans: Arabic font and RTL, or the letters break apart
        return f'<code class="ar">{c}</code>' if re.search("[؀-ۿ]", c) else f"<code>{c}</code>"
    return re.sub(r"\x00(\d+)\x00", lambda m: code(codes[int(m.group(1))]), t)


LIST = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def render_list(lines):
    out, stack = [], []  # stack of (indent, tag)
    for ln in lines:
        m = LIST.match(ln)
        if not m:  # continuation line of the previous item
            out.append("<br>" + inline(ln.strip()))
            continue
        ind, mark, text = len(m.group(1)), m.group(2), m.group(3)
        tag = "ol" if mark[0].isdigit() else "ul"
        while stack and ind < stack[-1][0]:
            out.append(f"</li></{stack.pop()[1]}>")
        if stack and ind == stack[-1][0]:
            out.append("</li>")
        else:
            out.append(f"<{tag}>")
            stack.append((ind, tag))
        out.append("<li>" + inline(text))
    while stack:
        out.append(f"</li></{stack.pop()[1]}>")
    return "".join(out)


def render(md):
    lines, out, i = md.split("\n"), [], 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
        elif s.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1:j])) + "</code></pre>")
            i = j + 1
        elif re.match(r"^#{1,6}\s", s):
            n = len(s) - len(s.lstrip("#"))
            out.append(f"<h{n}>{inline(s[n:].strip())}</h{n}>")
            i += 1
        elif re.match(r"^-{3,}$", s):
            out.append("<hr>")
            i += 1
        elif s.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            rows = []
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            head, body = rows[0], rows[2:]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(t + "</tbody></table>")
            i = j
        elif s.startswith(">"):
            j, inner = i, []
            while j < len(lines) and lines[j].strip().startswith(">"):
                inner.append(re.sub(r"^\s*>\s?", "", lines[j]))
                j += 1
            out.append("<blockquote>" + render("\n".join(inner)) + "</blockquote>")
            i = j
        elif LIST.match(ln):
            j, block = i, []
            while j < len(lines) and lines[j].strip() and (LIST.match(lines[j]) or lines[j].startswith("  ")):
                block.append(lines[j])
                j += 1
            out.append(render_list(block))
            i = j
        else:
            j, para = i, []
            while j < len(lines) and lines[j].strip() and not re.match(r"^(#{1,6}\s|```|\||>|-{3,}$)", lines[j].strip()) and not LIST.match(lines[j]):
                para.append(inline(lines[j].strip()))
                j += 1
            out.append("<p>" + "<br>".join(para) + "</p>")
            i = j
    return "\n".join(out)


def main():
    os.makedirs(os.path.join(ROOT, "docs", "pdf"), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="vyron-pdf-")
    for name, label in GUIDES:
        md = open(os.path.join(ROOT, "docs", name + ".md"), encoding="utf-8").read()
        body = render(md)
        if name == "USER_FLOW":
            for f, t in DIAGRAMS:
                src = "file:///" + os.path.abspath(os.path.join(ROOT, "assets", "diagrams", f + ".png")).replace("\\", "/")
                body += f'<section class="fig"><h2>{t}</h2><img src="{src}"></section>'
        page = (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>VYRON · {label}</title>'
                f'<style>{CSS}</style></head><body><div class="brand"><b>VYRON</b><span>{label}</span></div>{body}</body></html>')
        src = os.path.join(tmp, name + ".html")
        open(src, "w", encoding="utf-8").write(page)
        pdf = os.path.abspath(os.path.join(ROOT, "docs", "pdf", name + ".pdf"))
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                        f"--print-to-pdf={pdf}", "file:///" + src.replace("\\", "/")], check=True, capture_output=True, timeout=120)
        print(name, os.path.getsize(pdf) // 1024, "KB")


if __name__ == "__main__":
    main()
