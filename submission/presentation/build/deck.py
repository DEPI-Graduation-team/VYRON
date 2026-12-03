"""Build VYRON_Final_Presentation.pptx on the DEPI template (python-pptx).
Run: python build/assets.py  then  python build/deck.py"""
import copy, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = os.path.dirname(os.path.abspath(__file__))
PRES_DIR = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(PRES_DIR, "..", ".."))
IMG = os.path.join(HERE, "img")
A = lambda *p: os.path.join(ROOT, "assets", *p)
TEMPLATE = os.path.join(PRES_DIR, "DEPI-template.pptx")
OUT = os.path.join(PRES_DIR, "VYRON_Final_Presentation.pptx")

# DEPI palette (mandatory) + neutrals
G1, G2, BL, GD = "047954", "0FAB7D", "336EA8", "D7B119"
INK, MUTED, TINT, TINTB, WHITE = "1F2937", "5B6660", "E7F4EE", "EAF1F8", "FFFFFF"
FONT = "Arial"

prs = Presentation(TEMPLATE)

# ---- keep the template's footer pieces from slide 1, then drop every template slide
s1 = prs.slides[0]
FOOT = [copy.deepcopy(s._element) for s in s1.shapes if s.is_placeholder and s.placeholder_format.idx in (10, 11, 12)]
EYOUTH = next(s for s in s1.shapes if s.shape_type == 13)
EY_BLOB, EY_POS = EYOUTH.image.blob, (EYOUTH.left, EYOUTH.top, EYOUTH.width, EYOUTH.height)
EY_PATH = os.path.join(HERE, "img", "eyouth.png")
open(EY_PATH, "wb").write(EY_BLOB)
sld = prs.slides._sldIdLst
for sid in list(sld):
    prs.part.drop_rel(sid.rId)
    sld.remove(sid)
BLANK = prs.slide_layouts[0]


def rgb(h): return RGBColor.from_string(h)


def new_slide(notes):
    s = prs.slides.add_slide(BLANK)
    for el in FOOT:
        s.shapes._spTree.append(copy.deepcopy(el))
    for sh in s.placeholders:
        idx = sh.placeholder_format.idx
        if idx == 10:
            sh.text_frame.text = "Team 244"
        elif idx == 11:
            sh.text_frame.text = "VYRON · AI Automation Workflow with n8n"
    s.shapes.add_picture(EY_PATH, *EY_POS)
    s.notes_slide.notes_text_frame.text = notes
    return s


def text(s, x, y, w, h, runs, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0, spacing=4):
    """runs: str | list of paragraphs; a paragraph is str or list of (text, {opts})"""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(spacing)
        for t, o in ([(para, {})] if isinstance(para, str) else para):
            r = p.add_run()
            r.text = t
            f = r.font
            f.name, f.size = FONT, Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", False)
            f.color.rgb = rgb(o.get("color", color))
    return tb


def box(s, x, y, w, h, fill=TINT, line=None, radius=0.08, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(1.25)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    sh.text_frame.text = ""
    return sh


def circle(s, x, y, d, fill, label, size=18, color=WHITE):
    c = box(s, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), True, rgb(color)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return c


def title(s, t, sub=None):
    text(s, 1.95, 0.42, 9.55, 0.62, [[(t, {"size": 28, "bold": True, "color": G1})]], anchor=MSO_ANCHOR.MIDDLE)
    if sub:
        text(s, 1.95, 1.02, 9.55, 0.4, [[(sub, {"size": 15, "color": MUTED})]])


def presenter(s, who, photo):
    s.shapes.add_picture(os.path.join(IMG, photo), Inches(0.7), Inches(1.5), Inches(0.5), Inches(0.5))
    text(s, 1.3, 1.5, 4.5, 0.5, [[("Presented by ", {"size": 12, "color": MUTED}), (who, {"size": 12, "bold": True, "color": G1})]], anchor=MSO_ANCHOR.MIDDLE)


def pic(s, path, x, y, w=None, h=None):
    return s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)


def bullets(s, x, y, w, h, items, size=15, color=INK, dot=G2):
    paras = [[("●  ", {"size": size - 4, "color": dot}), (t, {"size": size, "color": color})] if isinstance(t, str) else t for t in items]
    return text(s, x, y, w, h, paras, size=size, spacing=7)


def flow(s, steps, x, y, w, h, gap=0.32, fills=None):
    n = len(steps)
    bw = (w - gap * (n - 1)) / n
    for i, (head, body) in enumerate(steps):
        fx = x + i * (bw + gap)
        f = (fills or [TINT] * n)[i]
        box(s, fx, y, bw, h, fill=f)
        dark = f in (G1, BL)
        text(s, fx + 0.15, y + 0.14, bw - 0.3, h - 0.28,
             [[(head, {"size": 17, "bold": True, "color": WHITE if dark else G1})],
              [(body, {"size": 14, "color": WHITE if dark else INK})]], spacing=4)
        if i < n - 1:
            ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(fx + bw + 0.05), Inches(y + h / 2 - 0.11), Inches(gap - 0.1), Inches(0.22))
            ar.fill.solid(); ar.fill.fore_color.rgb = rgb(GD); ar.line.fill.background()


TEAM = [  # presentation order
    ("Fares Hosni", "Team Leader", "Main pipeline · WhatsApp input · Dashboard · Infrastructure", "team-01-fares-hosni.png"),
    ("Mariam Georgi", "AI Agent", "System prompt and agent rules", "team-04-mariam-georgi.png"),
    ("Rana Masoud", "AI Tools", "log_food · save_note · Coach summary", "team-06-rana-masoud.png"),
    ("Fares Khattab", "Data", "Google Sheet data model", "team-03-fares-khattab.png"),
    ("Malak Ali", "Forms", "Workout and measurement forms", "team-05-malak-ali.png"),
    ("Amr Elshafey", "Automations", "9 PM reminder · 11:55 PM coach report", "team-02-amr-elshafey.png"),
]
FULL = {"Fares Hosni": "Fares Hosni Abdelaal Elsayed", "Mariam Georgi": "Mariam Amaneil Danial Georgi",
        "Rana Masoud": "Rana Rabea Ahmed Masoud", "Fares Khattab": "Fares Mahmoud Abdelrahman Khattab",
        "Malak Ali": "Malak Khaled Abo El Magd Ali", "Amr Elshafey": "Amr Elsayed Ahmed Elshafey"}

# =============== 1. Cover ===============
s = new_slide("فارس: صباح الخير. إحنا Team 244، ومشروعنا اسمه VYRON: مساعد للمدرب على الواتساب. "
              "هبدأ بالفكرة والصورة العامة، وبعدين كل واحد في الفريق هيشرح الجزء اللي عمله.")
text(s, 0.8, 1.75, 6.2, 1.1, [[("VYRON", {"size": 66, "bold": True, "color": G1})]])
text(s, 0.8, 2.85, 6.3, 0.55, [[("The gym coach's assistant on WhatsApp", {"size": 22, "bold": True, "color": INK})]])
text(s, 0.8, 3.45, 6.3, 0.75, [[("Follows up with every client all day, so the coach only reads one report.", {"size": 15, "color": MUTED})]])
rows = [("Track", "AI & Data Science · AI Automation Workflow with N8N Professional"), ("Team ID", "244"),
        ("Mentor", "Marwan Ahmed"), ("Team Leader", "Fares Hosni Abdelaal Elsayed"), ("Date", "December 2026")]
text(s, 0.8, 4.35, 6.4, 2.3, [[(k + ":  ", {"size": 14, "bold": True, "color": G1}), (v, {"size": 14, "color": INK})] for k, v in rows], spacing=5)
pic(s, A("brand", "vyron-og.jpg"), 7.35, 1.9, w=5.3)

# =============== 2. Hook + problem ===============
s = new_slide("فارس (الهوك): تخيلوا مدرب أونلاين عنده 30 عميل. كل يوم لازم يسأل كل واحد: أكلت إيه؟ اتمرنت؟ وزنك كام؟ "
              "يعني 30 شات في اليوم. يا إما يضيّع يومه في الرسايل، يا إما العملاء يبعدوا عن الخطة ومحدش ياخد باله. ودي المشكلة اللي حلّيناها.")
title(s, "One coach. 30 clients. 30 chats a day.")
text(s, 0.8, 1.6, 11.8, 0.6, [[("Online coaches can't follow up with every client, every day.", {"size": 20, "bold": True, "color": INK})]])
cards = [("Hours lost in chats", "Asking every client what they ate, whether they trained and what they weigh."),
         ("Clients drift silently", "Missed meals and skipped workouts go unnoticed until results stop."),
         ("No clear picture", "Everything is scattered across chats. No daily view of who needs help.")]
for i, (h, b) in enumerate(cards):
    x = 0.8 + i * 4.0
    box(s, x, 2.45, 3.7, 3.55, fill=TINT)
    circle(s, x + 0.3, 2.75, 0.75, [G1, BL, GD][i], str(i + 1), size=22)
    text(s, x + 0.3, 3.7, 3.1, 0.6, [[(h, {"size": 19, "bold": True, "color": G1})]])
    text(s, x + 0.3, 4.3, 3.1, 1.6, [[(b, {"size": 15, "color": INK})]])

# =============== 3. Idea + solution ===============
s = new_slide("فارس: الحل إن البوت هو اللي يتابع، والمدرب هو اللي يقرر. العميل بيكلّم VYRON عادي على الواتساب، بالنص أو الفويس أو الصورة. "
              "VYRON بيسجّل ويحسب ويفكّر، وآخر اليوم المدرب يوصله تقرير واحد. اللي بيميّزنا: الـAI بيفهم الكلام بس، والحساب كله بالكود من الشيت، فمفيش أرقام متخمّنة.")
title(s, "VYRON follows up. The coach decides.")
flow(s, [("Client chats", "Text, voice note or food photo on WhatsApp"),
         ("VYRON logs and calculates", "Compares with the plan, asks when unsure, reminds at 9 PM"),
         ("Coach reads one report", "At 11:55 PM: who needs attention first")],
     0.8, 1.65, 11.8, 1.45, fills=[TINT, TINT, TINT])
box(s, 0.8, 3.45, 11.8, 2.95, fill=G1)
text(s, 1.15, 3.65, 11.1, 0.6, [[("What makes it different", {"size": 15, "bold": True, "color": "BFE9D6"})]])
text(s, 1.15, 4.1, 11.1, 0.7, [[("The AI understands. The code calculates.", {"size": 26, "bold": True, "color": WHITE})]])
diffs = [("No guessing", "Unclear amount? It asks."), ("No new app", "WhatsApp + a Google Sheet."), ("Safe by design", "Only registered clients. No medical advice.")]
for i, (h, b) in enumerate(diffs):
    x = 1.15 + i * 3.75
    text(s, x, 5.0, 3.5, 1.2, [[(h, {"size": 16, "bold": True, "color": GD})], [(b, {"size": 14, "color": WHITE})]], spacing=3)

# =============== 4. End users + features ===============
s = new_slide("فارس: عندنا مستخدمين اتنين. العميل: بيسجّل أكله وتمرينه ووزنه بأسهل طريقة، وبياخد رد فوري. "
              "والمدرب: بيكتب الخطة مرة واحدة في شيت، وبعد كده بيقرا تقرير واحد، ويطلب ملخص أي عميل، ويفتح الداشبورد.")
title(s, "Two users, one conversation")
cols = [("Client", "Solves: following the plan without effort", G2,
         ["Logs food by text, voice note or photo", "Instant feedback: on plan, what's missing, or over", "Asks \"how much is left today?\"",
          "Workout and weight forms with a video per exercise", "Before/after progress card", "9 PM reminder only when something is missing"]),
        ("Coach", "Solves: following up without chatting all day", BL,
         ["Writes the plan once in a Google Sheet", "One nightly report: who needs attention first",
          "Notes on pain, questions and missing foods", "Week summary of any client on demand", "Dashboard: adherence, weight and per-lift status"])]
for i, (h, sub, c, items) in enumerate(cols):
    x = 0.8 + i * 6.0
    box(s, x, 1.6, 5.8, 4.95, fill=TINT if i == 0 else TINTB)
    circle(s, x + 0.3, 1.85, 0.65, c, h[0], size=20)
    text(s, x + 1.1, 1.82, 4.5, 0.45, [[(h, {"size": 22, "bold": True, "color": c})]])
    text(s, x + 1.1, 2.27, 4.5, 0.4, [[(sub, {"size": 13, "italic": True, "color": MUTED})]])
    bullets(s, x + 0.35, 2.9, 5.2, 3.6, items, size=15, dot=c)

# =============== 5. User journey ===============
s = new_slide("فارس: ده شكل الرحلة. العميل بيكلّم البوت على الواتساب (الشات ده بيانات تجريبية)، "
              "ولما يخلص تمرينه بيوصله لينك فورم يسجّل فيه الأوزان، والمدرب بيشوف كل ده في الداشبورد.")
title(s, "The user journey", "WhatsApp chat  →  form for structured data  →  coach dashboard")
pic(s, os.path.join(IMG, "chat-client.png"), 0.8, 1.55, h=5.15)
pic(s, os.path.join(IMG, "form-workout.png"), 4.0, 1.7, w=3.7)
pic(s, os.path.join(ROOT, "dashboard", "screenshots", "all-clients.png"), 7.95, 1.7, w=4.65)
for x, w, t in ((4.0, 3.7, "2 · Workout form: pick today's workout, then one page per exercise"),
                (7.95, 4.65, "3 · Coach dashboard: who needs follow-up")):
    text(s, x, 4.95, w, 0.8, [[(t, {"size": 14, "color": INK})]])
text(s, 4.0, 5.8, 8.6, 0.9, [[("1 · Chat (demo data): ", {"size": 14, "bold": True, "color": G1}),
                              ("food by text and voice, a note for the coach, then the form link with the VYRON preview", {"size": 14, "color": INK})]])

# =============== 6. Demo video ===============
s = new_slide("فارس: قبل ما ندخل في التفاصيل، ده فيديو قصير للبوت وهو شغال. "
              "(الفيديو 3:42 على اللينك اللي في السلايد. لو عايز تشغّله جوه البريزنتيشن: Insert > Video فوق المربع ده.)")
title(s, "See it in action")
f = box(s, 2.4, 1.6, 8.5, 4.78, fill="0B0C0B")
play = s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(6.3), Inches(3.55), Inches(0.9), Inches(0.8))
play.rotation = 90
play.fill.solid(); play.fill.fore_color.rgb = rgb(G2); play.line.fill.background()
text(s, 2.4, 4.6, 8.5, 0.5, [[("Demo video · 3:42", {"size": 16, "color": "C9D1CC"})]], align=PP_ALIGN.CENTER)
VIDEO_LINK = "https://depi-graduation-team.github.io/VYRON/vyron-demo.mp4"
for shp in (f, play):
    shp.click_action.hyperlink.address = VIDEO_LINK
text(s, 2.4, 6.5, 8.5, 0.4, [[("depi-graduation-team.github.io/VYRON/vyron-demo.mp4", {"size": 13, "color": MUTED})]], align=PP_ALIGN.CENTER)

# =============== 7. Tech stack ===============
s = new_slide("فارس: الأدوات: n8n هو المخ وفيه كل اللوجيك. Evolution API بوابة الواتساب. Google Sheets قاعدة البيانات وDrive للصور. "
              "OpenRouter للموديل والفويس، وGemini لوصف الصور. وكله شغال على Docker، وngrok بيدّي الفورمز لينك عام.")
title(s, "Languages, frameworks and tools")
tiles = [("n8n", "All logic: AI agent, tools, forms, schedules, dashboard", G1),
         ("Evolution API", "WhatsApp gateway: receives and sends messages", G2),
         ("Google Sheets + Drive", "Database for plans and logs; private folder for photos", BL),
         ("OpenRouter", "Chat model for the agent, voice transcription, image fallback", G1),
         ("Google Gemini", "Describes food photos", G2),
         ("Docker + ngrok", "Runs everything locally; public HTTPS link for forms", BL)]
for i, (h, b, c) in enumerate(tiles):
    r, k = divmod(i, 3)
    x, y = 0.8 + k * 4.0, 1.6 + r * 1.9
    box(s, x, y, 3.75, 1.65, fill=TINT if c != BL else TINTB)
    circle(s, x + 0.25, y + 0.3, 0.5, c, h[0], size=16)
    text(s, x + 0.9, y + 0.27, 2.7, 0.5, [[(h, {"size": 17, "bold": True, "color": c})]])
    text(s, x + 0.9, y + 0.75, 2.7, 0.85, [[(b, {"size": 13, "color": INK})]])
box(s, 0.8, 5.5, 11.8, 0.95, fill=G1)
text(s, 1.1, 5.55, 11.3, 0.85, [[("Languages:  ", {"size": 15, "bold": True, "color": GD}),
                                 ("JavaScript (n8n expressions)  ·  HTML/CSS (dashboard and form styling)  ·  Python (docs and diagram tooling)",
                                  {"size": 15, "color": WHITE})]], anchor=MSO_ANCHOR.MIDDLE)

# =============== 8. Architecture ===============
s = new_slide("فارس: دي الـarchitecture. كل حاجة شغالة على اللابتوب جوه Docker: n8n فيه 14 workflow، وEvolution للواتساب، وngrok للفورمز. "
              "برا: Google للبيانات والصور، والـAI بيتنده بس في الحتت اللي محتاجة فهم كلام.")
title(s, "Architecture")
pic(s, A("diagrams", "1-architecture.png"), 0.7, 1.5, h=5.25)
notes = [("14 workflows", "in n8n, plus one AI agent"), ("One laptop", "Docker runs n8n, Evolution API and ngrok"),
         ("AI only where needed", "understanding text, voice and photos"), ("Google", "Sheets as the database, Drive for photos")]
for i, (h, b) in enumerate(notes):
    y = 1.6 + i * 1.28
    box(s, 8.85, y, 3.75, 1.1, fill=TINT)
    text(s, 9.05, y + 0.12, 3.4, 0.9, [[(h, {"size": 16, "bold": True, "color": G1})], [(b, {"size": 13, "color": INK})]], spacing=2)

# =============== 9. Team ===============
s = new_slide("فارس: ده الفريق. إحنا 6، وكل واحد مسؤول عن جزء. وهنشرح بنفس ترتيب ما الرسالة بتمشي في السيستم: "
              "أنا هبدأ بالـMain، وبعدين مريم البرومت، ورنا الأدوات، وفارس خطاب الشيت، وملك الفورمز، وعمرو التقارير، وأقفل أنا بالداشبورد.")
title(s, "The team, in presentation order")
for i, (nm, role, part, ph) in enumerate(TEAM):
    r, k = divmod(i, 3)
    x, y = 0.8 + k * 4.0, 1.6 + r * 2.5
    box(s, x, y, 3.75, 2.25, fill=TINT if r == 0 else TINTB)
    pic(s, os.path.join(IMG, ph), x + 0.22, y + 0.3, 1.25, 1.25)
    circle(s, x + 1.2, y + 0.22, 0.42, GD, str(i + 1), size=14, color=INK)
    text(s, x + 1.65, y + 0.28, 2.0, 0.7, [[(FULL[nm], {"size": 13, "bold": True, "color": G1})]], spacing=0)
    text(s, x + 1.65, y + 1.02, 2.0, 0.4, [[(role, {"size": 13, "bold": True, "color": BL})]])
    text(s, x + 0.22, y + 1.65, 3.35, 0.55, [[(part, {"size": 12, "color": INK})]])

# =============== 10. Main pipeline (Fares Hosni) ===============
s = new_slide("فارس: أول ما رسالة توصل: الفلتر بيشيل الجروبات ورسايل البوت نفسه. لو الرقم رقم المدرب، بتروح لملخص العميل. "
              "لو رقم مش في الشيت، البوت مبيردش خالص. الفويس بيتفرّغ لنص والصورة بتتوصف، ولو الموديل المجاني وقع فيه بديل. "
              "والـBuffer بيستنى 15 ثانية عشان لو العميل بعت 3 رسايل ورا بعض يترد عليهم مرة واحدة. "
              "وبعدها الرسالة بتوصل للـAgent… وهنا أسلّم لمريم.")
title(s, "1 · From a WhatsApp message to the agent")
presenter(s, "Fares Hosni", "team-01-fares-hosni.png")
flow(s, [("Receive", "Evolution API trigger"), ("Filter", "Skip groups and the bot's own messages"),
         ("Who is it?", "Coach → summary; unknown number → no reply")], 0.8, 2.25, 11.8, 1.3)
flow(s, [("Understand media", "Voice → text (OpenRouter); photo → Gemini, fallback model if it fails"),
         ("Buffer 15 s", "Merges back-to-back messages into one reply"), ("AI Agent", "Gets the message + client context")],
     0.8, 3.95, 11.8, 1.45, fills=[TINT, TINT, G1])
box(s, 0.8, 5.75, 11.8, 0.75, fill=TINTB)
text(s, 1.05, 5.75, 11.3, 0.75, [[("Reliability:  ", {"size": 14, "bold": True, "color": BL}),
                                  ("any failing workflow sends a WhatsApp alert with the error.", {"size": 14, "color": INK})]], anchor=MSO_ANCHOR.MIDDLE)

# =============== 11. Agent prompt (Mariam) ===============
s = new_slide("مريم: دي التعليمات اللي الـAgent ماشي عليها. كل رسالة بيدخل معاها سياق العميل: خطته، واللي سجّله النهارده، وقايمة الأكلات، وحساب اليوم محسوب بالكود. "
              "والقواعد: ميخمّنش كميات أبداً ويسأل، والأرقام من الأدوات بس، ومفيش نصايح طبية. "
              "ولما يفهم الأكل والكمية، بينادي أداة… وهنا أسلّم لرنا.")
title(s, "2 · The agent's brain: the system prompt")
presenter(s, "Mariam Georgi", "team-04-mariam-georgi.png")
box(s, 0.8, 2.2, 5.8, 4.3, fill=TINT)
text(s, 1.1, 2.4, 5.3, 0.5, [[("What the agent sees with every message", {"size": 17, "bold": True, "color": G1})]])
bullets(s, 1.1, 3.0, 5.3, 3.4, ["Client name, today's date and time", "Today's meal plan (MealPlan)", "What was already logged today",
                                "Known foods and their units (Foods)", "Today's totals, computed by code"], size=15)
box(s, 6.8, 2.2, 5.8, 4.3, fill=TINTB)
text(s, 7.1, 2.4, 5.3, 0.5, [[("Rules it follows", {"size": 17, "bold": True, "color": BL})]])
bullets(s, 7.1, 3.0, 5.3, 3.4, ["Never guess an amount: ask in grams or units", "Numbers only from tools or code",
                                "Unknown food → note for the coach", "Pain, supplements, medical → note, no advice",
                                "Short, friendly Egyptian Arabic", "Form links through placeholders, never typed"], size=15, dot=BL)

# =============== 12. Tools (Rana) ===============
s = new_slide("رنا: الـAgent مبيحسبش. بينادي log_food: الأداة بتجيب السعرات والبروتين من شيت Foods، وتقارن بالوجبة في الخطة بهامش 10%، "
              "وترجّع: تمام، أو ناقص كذا، أو زيادة كذا، وحساب اليوم كله. وsave_note بتسجل ملاحظة للمدرب: أحمر للألم، وأصفر للعزومات والأسئلة. "
              "وكمان لما المدرب يبعت رقم عميل، بيوصله ملخص الأسبوع وآخر صور. وكل ده بيتكتب في الشيت… أسلّم لفارس خطاب.")
title(s, "3 · The tools: the code does the math")
presenter(s, "Rana Masoud", "team-06-rana-masoud.png")
box(s, 0.8, 2.2, 4.35, 4.3, fill=TINT)
text(s, 1.05, 2.35, 3.9, 0.5, [[("log_food", {"size": 18, "bold": True, "color": G1})]])
steps = ["Match each food in Foods", "kcal and protein = qty × per unit", "Compare with the planned meal (±10%)",
         "Return: on plan / missing / over", "Write FoodLog and return day totals"]
for i, t in enumerate(steps):
    y = 2.9 + i * 0.68
    circle(s, 1.05, y, 0.42, G1, str(i + 1), size=13)
    text(s, 1.6, y - 0.02, 3.45, 0.5, [[(t, {"size": 14, "color": INK})]], anchor=MSO_ANCHOR.MIDDLE)
box(s, 5.35, 2.2, 3.4, 4.3, fill=TINTB)
text(s, 5.6, 2.35, 3.0, 0.5, [[("save_note", {"size": 18, "bold": True, "color": BL})]])
lv = [("Red", "pain or injury", "C0392B"), ("Yellow", "special day, question, missing food", GD), ("Info", "anything else the coach should know", BL)]
for i, (h, b, c) in enumerate(lv):
    y = 2.95 + i * 0.95
    circle(s, 5.6, y + 0.05, 0.32, c, "", size=8)
    text(s, 6.05, y, 2.6, 0.9, [[(h, {"size": 14, "bold": True, "color": INK})], [(b, {"size": 13, "color": MUTED})]], spacing=1)
text(s, 5.6, 5.85, 3.0, 0.55, [[("Shows in tonight's report.", {"size": 13, "italic": True, "color": BL})]])
text(s, 8.95, 2.2, 3.7, 0.4, [[("Coach summary on demand", {"size": 15, "bold": True, "color": G1})]])
pic(s, os.path.join(IMG, "chat-summary.png"), 8.95, 2.65, w=3.65)

# =============== 13. Data structure (Fares Khattab) ===============
s = new_slide("فارس خطاب: كل البيانات في Google Sheet واحد. كل تاب فيه رقم العميل، فإضافة عميل جديد صف واحد. "
              "المدرب بيكتب الخطة في Clients وMealPlan وWorkoutPlan وFoods، والبوت بيكتب اللوجز والملاحظات وصف Daily كل ليلة. "
              "البيانات بتدخل من الواتساب والفورمز، بتتخزن في الشيت والصور في Drive، والـAgent والتقارير والداشبورد بيقروا منها. "
              "أما التمرين والوزن فبيدخلوا من الفورمز… أسلّم لملك.")
title(s, "4 · Data structure: one Google Sheet")
presenter(s, "Fares Khattab", "team-03-fares-khattab.png")
pic(s, A("diagrams", "6-data-map.png"), 0.8, 2.2, w=7.3)
dflow = [("Collected", "WhatsApp messages and forms"), ("Stored", "Sheet tabs keyed by phone; photos in a private Drive folder"),
         ("Accessed", "Agent, reminders, report, coach summary, dashboard")]
for i, (h, b) in enumerate(dflow):
    y = 2.2 + i * 1.18
    box(s, 8.35, y, 4.25, 1.02, fill=[TINT, TINTB, TINT][i])
    text(s, 8.55, y + 0.1, 3.9, 0.85, [[(h, {"size": 15, "bold": True, "color": [G1, BL, G1][i]})], [(b, {"size": 13, "color": INK})]], spacing=2)
text(s, 8.35, 5.8, 4.25, 0.7, [[("Formulas compute plan calories (kcal_auto) so the coach sees totals while writing the plan.", {"size": 12, "color": MUTED})]])

# =============== 14. Forms (Malak) ===============
s = new_slide("ملك: التمرين فيه أرقام كتير: لكل مجموعة وزن وعدات، فالشات مش مناسب. عشان كده عملنا فورمين. "
              "فورم التمرين: يختار تمرين النهارده، وصفحة لكل تمرين فيها رينج العدات وفيديو، وصفحة مراجعة، ومبيتسجلش مرتين في نفس اليوم. "
              "وفورم القياسات: الوزن والمقاسات وصورة، والصورة بتتحفظ في Drive، وبيوصل للعميل كارت قبل وبعد. "
              "وآخر اليوم مين بيجمّع كل ده؟… أسلّم لعمرو.")
title(s, "5 · Forms for the numbers")
presenter(s, "Malak Ali", "team-05-malak-ali.png")
pic(s, os.path.join(IMG, "form-workout.png"), 0.8, 2.25, w=4.3)
box(s, 5.35, 2.2, 3.55, 4.3, fill=TINT)
text(s, 5.6, 2.35, 3.1, 0.5, [[("Workout form", {"size": 18, "bold": True, "color": G1})]])
bullets(s, 5.6, 2.95, 3.15, 3.5, ["Pick today's workout (✓ done this week)", "One page per exercise: rep range + video",
                                  "Review page, back to any exercise", "No double logging the same day", "One WorkoutLog row per set"], size=14)
box(s, 9.1, 2.2, 3.5, 4.3, fill=TINTB)
text(s, 9.35, 2.35, 3.1, 0.5, [[("Measurements form", {"size": 18, "bold": True, "color": BL})]])
bullets(s, 9.35, 2.95, 3.1, 3.5, ["Weight required; tape measures and photo optional", "Photo saved to a private Drive folder",
                                  "Before/after card sent on WhatsApp", "Card built from a template, not generative AI"], size=14, dot=BL)

# =============== 15. Automations (Amr) ===============
s = new_slide("عمرو: الساعة 9 بالليل البوت بيبعت تذكير، بس للي ناقصه حاجة: وجبة مش متسجلة، أو تمرين متأخر، أو وزن الجمعة. "
              "والساعة 11:55 بيبعت للمدرب تقرير واحد، اللي محتاجين متابعة الأول، ومعاهم الملاحظات. وكمان بيكتب صف لكل عميل في تاب Daily. "
              "والصف ده بيروح فين؟… أسلّم لفارس.")
title(s, "6 · Closing the day: reminder and coach report")
presenter(s, "Amr Elshafey", "team-02-amr-elshafey.png")
text(s, 0.8, 2.2, 5.6, 0.4, [[("9:00 PM  ·  ", {"size": 17, "bold": True, "color": GD}), ("Client reminder", {"size": 17, "bold": True, "color": G1})]])
pic(s, os.path.join(IMG, "chat-reminder.png"), 0.8, 2.7, w=3.6)
bullets(s, 0.8, 5.45, 5.6, 1.2, ["Only when something is missing", "Unlogged meals, late workouts, Friday weigh-in"], size=14)
text(s, 6.6, 2.2, 6.0, 0.4, [[("11:55 PM  ·  ", {"size": 17, "bold": True, "color": GD}), ("Coach report", {"size": 17, "bold": True, "color": G1})]])
pic(s, os.path.join(IMG, "chat-report.png"), 6.6, 2.7, w=3.6)
bullets(s, 10.35, 2.75, 2.3, 3.6, ["Attention first", "Notes: pain, questions", "One Daily row per client → dashboard"], size=14)

# =============== 16. Dashboard (Fares Hosni) ===============
s = new_slide("فارس: صف Daily ده هو اللي بيغذّي الداشبورد. المدرب يشوف كل العملاء: الالتزام بالأكل والبروتين والتمارين، ومين محتاج متابعة. "
              "أو عميل واحد: الوزن، والأكل قصاد الخطة، وحالة كل تمرين: بيزيد، أو جاهز يزوّد، أو ثابت، أو أقل. (الصور ببيانات ديمو.)")
title(s, "7 · The coach dashboard")
presenter(s, "Fares Hosni", "team-01-fares-hosni.png")
pic(s, os.path.join(ROOT, "dashboard", "screenshots", "all-clients.png"), 0.8, 2.2, w=7.4)
box(s, 8.45, 2.2, 4.15, 4.3, fill=TINT)
text(s, 8.7, 2.35, 3.7, 0.5, [[("What the coach sees", {"size": 17, "bold": True, "color": G1})]])
bullets(s, 8.7, 2.95, 3.75, 3.5, ["Adherence score per client", "Protein, workouts and logging rates", "Who needs follow-up most",
                                  "One client: weight, food vs plan", "Per-lift status: rising, ready to increase, flat, lower"], size=14)

# =============== 17. Live app + testing ===============
s = new_slide("فارس: الحالة دلوقتي: الـ14 workflow منشورين وشغالين على n8n وEvolution، والفورمز عليها لينك عام. "
              "الاختبار: كل workflow اتجرّب لوحده في n8n، وبعدين end-to-end على الواتساب من أرقام تجربة: نص وفويس وصورة وفورمز وتقرير. "
              "وجرّبنا الحالات الصعبة: رسايل ورا بعض، وأكلة مش معروفة، وتسجيل الفورم مرتين، ووقوع الموديل. الخطوة الجاية أسبوع تجربة مع عملاء حقيقيين.")
title(s, "Live application and testing")
box(s, 0.8, 1.6, 4.2, 4.9, fill=G1)
text(s, 1.1, 1.8, 3.7, 0.5, [[("Current state", {"size": 18, "bold": True, "color": GD})]])
bullets(s, 1.1, 2.4, 3.7, 4.0, ["14 workflows published and running", "WhatsApp through Evolution API", "Public HTTPS forms through ngrok",
                                "Error alerts on WhatsApp", "Public demo site: dashboard with demo data"], size=15, color=WHITE, dot=GD)
phases = [("Unit", "Each workflow run on its own in n8n with test data", G1),
          ("Integration", "End-to-end on WhatsApp: text, voice, photo, forms, report", G2),
          ("Edge cases", "Rapid messages, unknown foods, double form submits, AI model failure", BL),
          ("Next: pilot", "One week with real clients and coach feedback", GD)]
for i, (h, b, c) in enumerate(phases):
    y = 1.6 + i * 1.25
    box(s, 5.25, y, 7.35, 1.07, fill=TINT if c != BL else TINTB)
    circle(s, 5.45, y + 0.22, 0.62, c, str(i + 1), size=16, color=WHITE if c != GD else INK)
    text(s, 6.3, y + 0.12, 6.1, 0.9, [[(h, {"size": 16, "bold": True, "color": INK})], [(b, {"size": 14, "color": MUTED})]], spacing=1)

# =============== 18. Deliverables + timeline ===============
s = new_slide("فارس: اللي بنسلّمه: البوت بالـ14 workflow، والفورمز، والداشبورد، وأدلة المدرب والعميل والـuser flow، والريبو على GitHub، وفيديو الديمو. "
              "واشتغلنا حوالي شهر على 4 مراحل.")
title(s, "Deliverables and timeline")
box(s, 0.8, 1.6, 4.6, 4.9, fill=TINT)
text(s, 1.1, 1.8, 4.1, 0.5, [[("Deliverables", {"size": 18, "bold": True, "color": G1})]])
bullets(s, 1.1, 2.4, 4.1, 4.0, ["WhatsApp bot: 14 n8n workflows", "Workout and measurement forms", "Coach dashboard",
                                "Coach guide, client guide, user flow (PDF)", "GitHub repository and demo site", "Demo video"], size=15)
weeks = [("Week 1", "Planning and Google Sheet design"), ("Week 2", "Main flow, AI agent and tools"),
         ("Week 3", "Forms, reminder and coach report"), ("Week 4", "Dashboard, testing and documentation")]
line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.0), Inches(3.08), Inches(6.4), Inches(0.06))
line.fill.solid(); line.fill.fore_color.rgb = rgb("C9D1CC"); line.line.fill.background()
for i, (w_, b) in enumerate(weeks):
    x = 5.85 + i * 1.7
    circle(s, x + 0.45, 2.75, 0.7, [G1, G2, BL, GD][i], str(i + 1), size=18, color=WHITE if i < 3 else INK)
    text(s, x, 3.65, 1.6, 0.4, [[(w_, {"size": 15, "bold": True, "color": G1})]], align=PP_ALIGN.CENTER)
    text(s, x, 4.05, 1.6, 1.2, [[(b, {"size": 13, "color": INK})]], align=PP_ALIGN.CENTER)
text(s, 5.85, 5.6, 6.8, 0.5, [[("About one month in total", {"size": 14, "italic": True, "color": MUTED})]], align=PP_ALIGN.CENTER)

# =============== 19. Next version ===============
s = new_slide("فارس: الفيرجن الجاية: حالة جاهز يزوّد تبقى حسب رينج العدات بتاع كل تمرين، وكود سري في لينكات الفورم، "
              "وتعديل وجبة اتسجلت غلط، واختيار التمرين بضغطة واحدة، ونقل التشغيل من اللابتوب لسيرفر.")
title(s, "What's next")
nxt = [("Smarter progress", "\"Ready to increase\" based on each exercise's rep range"), ("Secure links", "A secret code in every form link"),
       ("Edit a meal", "Fix or delete a meal logged by mistake"), ("One-tap workout", "Choose the workout straight from the link page"),
       ("Move to a server", "Run 24/7 without the laptop"), ("Pilot with real clients", "One week with a coach and real clients")]
for i, (h, b) in enumerate(nxt):
    r, k = divmod(i, 3)
    x, y = 0.8 + k * 4.0, 1.7 + r * 2.35
    box(s, x, y, 3.75, 2.05, fill=TINT if (i % 2 == 0) else TINTB)
    circle(s, x + 0.25, y + 0.25, 0.55, [G1, BL][i % 2], str(i + 1), size=16)
    text(s, x + 0.25, y + 0.95, 3.3, 0.45, [[(h, {"size": 17, "bold": True, "color": [G1, BL][i % 2]})]])
    text(s, x + 0.25, y + 1.38, 3.3, 0.6, [[(b, {"size": 13, "color": INK})]])

# =============== 20. Thank you ===============
s = new_slide("فارس: شكراً لكم. ومستعدين لأي أسئلة.")
text(s, 0.8, 1.9, 6.5, 1.2, [[("Thank you", {"size": 60, "bold": True, "color": G1})]])
text(s, 0.8, 3.1, 6.5, 0.7, [[("Questions and feedback are welcome", {"size": 22, "color": INK})]])
text(s, 0.8, 4.1, 6.5, 1.6, [[("GitHub:  ", {"size": 15, "bold": True, "color": G1}), ("github.com/DEPI-Graduation-team/VYRON", {"size": 15, "color": INK})],
                             [("Live:  ", {"size": 15, "bold": True, "color": G1}), ("depi-graduation-team.github.io/VYRON", {"size": 15, "color": INK})],
                             [("Team:  ", {"size": 15, "bold": True, "color": G1}), ("244  ·  Team Leader: Fares Hosni", {"size": 15, "color": INK})]], spacing=8)
pic(s, A("brand", "vyron-og.jpg"), 7.35, 1.9, w=5.3)

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
