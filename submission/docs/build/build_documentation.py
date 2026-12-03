"""Builds submission/docs/VYRON_Documentation.docx (English). Run: python submission/docs/build/build_documentation.py"""
import os
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Inches
from docx_helpers import (ROOT, GREEN, TEAL, BLUE, GREY, CONTENT_W, new_document, para, bullets, steps, callout,
                          table, image, images_row, hyperlink, page_break, toc, rich, border)

GITHUB = "https://github.com/DEPI-Graduation-team/VYRON"
LIVE = "https://depi-graduation-team.github.io/VYRON/"
VIDEO = "https://depi-graduation-team.github.io/VYRON/vyron-demo.mp4"

TEAM = [
    ("Fares Hosni Abdelaal Elsayed", "Team Leader · Core flow & infrastructure",
     "Main workflow, WhatsApp input (voice/image to text), 15-second buffer, coach dashboard, VYRON links (form-link preview), error alerts, public pages, Docker / Evolution API / ngrok setup, integration"),
    ("Mariam Amaneil Danial Georgi", "AI agent behaviour", "System prompt of the AI agent: how it reads meals, when it asks, when it calls each tool, and what it must never do"),
    ("Rana Rabea Ahmed Masoud", "Agent tools & coach summary", "log_food and save_note tools, and the Coach summary workflow"),
    ("Fares Mahmoud Abdelrahman Khattab", "Data design", "The Google Sheet: all tabs, columns, formulas and the data structure"),
    ("Malak Khaled Abo El Magd Ali", "Forms", "Workout form and Measure form workflows, including the before/after card"),
    ("Amr Elsayed Ahmed Elshafey", "Scheduled workflows", "Clients 9 PM reminder and the 11:55 PM coach report"),
]

doc = new_document("VYRON — Project Documentation  ·  Team 244  ·  DEPI AI Automation Workflow with N8N")

# ---------------------------------------------------------------- cover
for _ in range(2):
    doc.add_paragraph()
image(doc, "assets/brand/vyron-og.jpg", 5.2)
p = para(doc, "VYRON", style="Title", align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
para(doc, "A WhatsApp coaching assistant for gym coaches", size=16, color=BLUE, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para(doc, "Project Documentation", size=13, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, after=18)
cover = [("Track", "AI & Data Science — AI Automation Workflow with N8N Professional"), ("Team ID", "244"),
         ("Mentor", "Marwan Ahmed"), ("Team Leader", "Fares Hosni Abdelaal Elsayed"),
         ("Team members", "Mariam Amaneil Danial Georgi · Rana Rabea Ahmed Masoud · Fares Mahmoud Abdelrahman Khattab · "
                          "Malak Khaled Abo El Magd Ali · Amr Elsayed Ahmed Elshafey"),
         ("Date", "December 2026")]
table(doc, ["Item", "Details"], cover, [1.5, 4.8], size=10.5)
para(doc, "Digital Egypt Pioneers Initiative (DEPI)", size=10, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER)
page_break(doc)

# ---------------------------------------------------------------- doc info + toc
doc.add_heading("Document information", level=1)
table(doc, ["Field", "Value"], [
    ("Version", "1.0 — final submission"),
    ("Source code", GITHUB),
    ("Live application", LIVE),
    ("Video demo", VIDEO),
    ("Related documents", "Coach guide, Client guide, User flow & architecture (Arabic, in the repository under docs/)"),
], [1.6, 4.7])
doc.add_heading("Contents", level=1)
toc(doc)
page_break(doc)

# ---------------------------------------------------------------- 1 abstract
doc.add_heading("1. Abstract", level=1)
para(doc, "Online fitness coaches manage 20–40 clients at a time. Following up every day on what each client ate, whether they "
          "trained and how their weight is moving is the part of the job that does not scale: the coach either spends the day in "
          "WhatsApp chats or clients quietly drift away from the plan.")
para(doc, "**VYRON** is a WhatsApp assistant that does this follow-up for the coach. Clients talk to it in Egyptian Arabic by text, "
          "voice note or photo. An AI agent understands what they ate, and code — not the AI — calculates calories and protein from "
          "the coach's own food table and compares them with the client's meal plan. Workouts and body measurements are logged "
          "through short web forms, progress photos become a before/after card, and every night the coach receives one report "
          "listing who needs attention first. A web dashboard shows trends per client.")
para(doc, "The whole system is built in **n8n** as 14 workflows (about 230 nodes), with **Evolution API** for WhatsApp, "
          "**Google Sheets** as the database, **Google Drive** for photos, and AI models through **OpenRouter** and **Google Gemini**.")
callout(doc, "**VYRON follows up. The coach decides.**  The bot never changes a plan and never gives medical or supplement advice; "
             "anything that needs the coach becomes a note in the nightly report.")

# ---------------------------------------------------------------- 2 introduction
doc.add_heading("2. Introduction", level=1)
doc.add_heading("2.1 Problem", level=2)
para(doc, "A coach's value is the plan and the decisions; most of the time, however, goes into repetitive follow-up:")
bullets(doc, [
    "Asking each client every day what they ate and in what quantities, then estimating calories by eye.",
    "Chasing workout logs (exercise, sets, reps and weight) that arrive as messy chat messages, or not at all.",
    "Noticing too late that a client stopped logging, skipped workouts or has been eating far off-plan for a week.",
    "Answering the same questions (\"what's for lunch?\", \"how much is left today?\") many times a day.",
])
doc.add_heading("2.2 Objectives", level=2)
bullets(doc, [
    "Let clients log meals in natural Egyptian Arabic through WhatsApp — text, voice or photo — with no app to install.",
    "Calculate calories and protein **deterministically** from the coach's food table, never from AI guesses.",
    "Collect structured workout and body-measurement data through simple forms.",
    "Give the coach one prioritised daily report, an on-demand client summary and a trends dashboard.",
    "Keep the coach in control: the plan lives in a Google Sheet the coach already knows how to edit.",
])
doc.add_heading("2.3 Scope", level=2)
table(doc, ["In scope", "Out of scope (by design)"], [
    ("Meal logging and comparison with the plan (±10%)", "Changing or generating meal / workout plans"),
    ("Workout and measurement logging through forms", "Medical, injury or supplement advice"),
    ("Daily reminders, nightly coach report, client summary, dashboard", "Payments, subscriptions, client onboarding by the bot"),
    ("Notes for the coach (pain, special days, questions, unknown foods)", "Answering numbers that are not registered clients"),
    ("Arabic (Egyptian) conversation", "Other languages"),
], [3.15, 3.15])

# ---------------------------------------------------------------- 3 existing solutions
doc.add_heading("3. Existing approaches and our approach", level=1)
table(doc, ["Approach", "Limitation"], [
    ("Manual follow-up on WhatsApp", "Does not scale with the number of clients; calorie estimates are rough; nothing is recorded in a structured way."),
    ("Shared spreadsheets filled by clients", "Clients stop filling them; no feedback at the moment of eating."),
    ("Calorie-tracking and coaching apps", "Clients must install an app and search foods in a generic database; the coach's own plan and food list are not the reference."),
], [2.0, 4.3])
para(doc, "VYRON keeps the channel clients already use (WhatsApp) and the tool the coach already uses (a spreadsheet), and puts "
          "automation in between. Its distinguishing ideas:")
bullets(doc, [
    "**The AI understands. The code calculates.** The language model only extracts what was eaten and how much; numbers come from the `Foods` table.",
    "**It asks instead of guessing.** If a quantity is unclear (\"a plate\", \"a spoon\"), the bot asks for grams or units.",
    "**Coach-first output.** One nightly report sorted by who needs attention, not a stream of notifications.",
])

# ---------------------------------------------------------------- 4 requirements
doc.add_heading("4. Requirements", level=1)
doc.add_heading("4.1 Functional requirements", level=2)
table(doc, ["ID", "Requirement"], [
    ("FR-1", "Accept client messages on WhatsApp as text, voice note or image, and convert voice and images to text."),
    ("FR-2", "Merge messages sent within 15 seconds into one request."),
    ("FR-3", "Identify the meal, foods and quantities; ask when a quantity is missing or ambiguous."),
    ("FR-4", "Compute calories and protein from the `Foods` table, compare with the planned meal (±10%) and reply: on plan / missing X / over by Y."),
    ("FR-5", "Answer plan questions: what to eat in a meal, the next meal, calories and protein left today."),
    ("FR-6", "Record notes for the coach: pain or injury (red), special days, questions only the coach can answer and unknown foods (yellow)."),
    ("FR-7", "Send a workout form link: one page per exercise with rep range and video, a review page, and one row per set in `WorkoutLog`."),
    ("FR-8", "Send a measurement form link: weight (required), tape measures and a front photo (optional); create a before/after card when an earlier photo exists."),
    ("FR-9", "At 9 PM, remind only clients who are missing meals, are behind on weekly workouts, or have not weighed in on Friday."),
    ("FR-10", "At 11:55 PM, send the coach one report ordered by priority and write one `Daily` row per client."),
    ("FR-11", "When the coach sends a client's number, reply with the week summary and the last 3 progress photos."),
    ("FR-12", "Provide a password-protected dashboard for all clients and for one client."),
    ("FR-13", "Alert the team on WhatsApp whenever any workflow fails."),
], [0.7, 5.6])
doc.add_heading("4.2 Non-functional requirements", level=2)
table(doc, ["Area", "Requirement"], [
    ("Security", "Reply only to numbers listed in `Clients`; accept coach commands only from the coach number; protect the dashboard with basic authentication; keep all secrets in n8n credentials."),
    ("Privacy", "Progress photos stay in a private Drive folder; cards are sent only to the client; no health advice is given."),
    ("Accuracy", "Calories and protein are computed by code from coach-approved values; the AI never invents quantities."),
    ("Reliability", "Image description falls back to a second model; duplicate form submissions are blocked; any failure triggers an alert."),
    ("Usability", "Egyptian Arabic, short replies, no app to install, mobile-friendly dark-themed forms."),
    ("Maintainability", "The coach edits plans and foods in a spreadsheet; workflows are exported to the repository with an import guide."),
    ("Cost", "Only AI calls cost money; templates and calculations run inside n8n at no cost."),
], [1.3, 5.0])

# ---------------------------------------------------------------- 5 users
doc.add_heading("5. Users and use cases", level=1)
doc.add_heading("5.1 End users", level=2)
table(doc, ["User", "Needs", "How VYRON helps"], [
    ("**Coach**", "Know who is off-plan without reading every chat; keep control of plans; save time.",
     "Nightly prioritised report, client summary on demand, dashboard, notes for anything that needs a decision."),
    ("**Client**", "Log quickly, know where they stand today, get reminded only when needed.",
     "Logging by text, voice or photo; instant feedback; plan answers; short forms; before/after card."),
], [1.0, 2.4, 2.9])
doc.add_heading("5.2 User stories", level=2)
table(doc, ["As a…", "I want to…", "So that…"], [
    ("client", "send \"2 eggs, a loaf and 200 g of beans\" after breakfast", "my meal is logged and I know if I am on plan"),
    ("client", "send a voice note or a photo of my plate", "I can log without typing"),
    ("client", "ask how many calories are left today", "I can plan the rest of the day"),
    ("client", "open a link after training and enter sets, reps and weight", "my workout is recorded accurately"),
    ("client", "receive a before/after card when I upload a new photo", "I can see my progress"),
    ("coach", "receive one report at night", "I know who needs attention first"),
    ("coach", "send a client's number to the bot", "I get that client's week and latest photos instantly"),
    ("coach", "open a dashboard", "I can see trends and decide when to increase weights"),
], [0.8, 3.0, 2.5])
doc.add_heading("5.3 Coach journey", level=2)
image(doc, "assets/diagrams/4-coach-journey.png", CONTENT_W, "Figure 1 — Coach journey: set up a client once, then follow up through the report and the dashboard.")

# ---------------------------------------------------------------- 6 architecture
doc.add_heading("6. System architecture", level=1)
image(doc, "assets/diagrams/1-architecture.png", CONTENT_W, "Figure 2 — Components. Everything runs on one machine in Docker; Google services hold data and photos.")
table(doc, ["Component", "Role"], [
    ("n8n (Docker)", "Runs all logic: 14 workflows, the AI agent and its tools, forms, schedules and the dashboard."),
    ("Evolution API (Docker)", "WhatsApp gateway: receives messages through a webhook and sends replies."),
    ("ngrok", "Gives the forms, link pages and public pages a public HTTPS address."),
    ("Google Sheets", "Database: plans, foods, logs, notes and the daily summary table."),
    ("Google Drive", "Private folder for progress photos and the link-preview image."),
    ("OpenRouter", "Chat model of the agent, voice transcription, and image-description fallback."),
    ("Google Gemini", "Image description (first choice)."),
], [1.8, 4.5])
doc.add_heading("6.1 Message journey", level=2)
para(doc, "Every incoming WhatsApp message goes through the `Main` workflow:")
steps(doc, [
    "**Filter** — ignore groups, broadcasts and the bot's own messages.",
    "**Coach?** — messages from the coach number go to the Coach summary workflow.",
    "**Known client?** — the number is looked up in `Clients`; unknown numbers get no reply at all.",
    "**WhatsApp input** — text passes through; images go to Gemini (fallback: an OpenRouter vision model); voice notes are transcribed through OpenRouter.",
    "**Buffer 15s** — messages that arrive back-to-back are merged.",
    "**Client context** — today's plan, today's log, the `Foods` list and today's totals are prepared by code.",
    "**AI agent** — understands the message and calls `log_food` or `save_note` when needed (memory: last 10 messages per client).",
    "**Reply** — form-link placeholders are replaced with the client's links and the answer is sent on WhatsApp.",
])
image(doc, "assets/diagrams/2-message-journey.png", 5.6, "Figure 3 — Message journey inside the Main workflow.")
doc.add_heading("6.2 Daily cycle", level=2)
image(doc, "assets/diagrams/5-daily-cycle.png", CONTENT_W, "Figure 4 — Who does what during the day. The week runs Saturday to Friday.")

# ---------------------------------------------------------------- 7 workflows
doc.add_heading("7. Workflows", level=1)
para(doc, "The system is split into 14 n8n workflows. Each one has a single responsibility and an owner in the team.")
table(doc, ["#", "Workflow", "Trigger", "Responsibility", "Owner"], [
    ("01", "Main", "Every WhatsApp message", "Routing, client check, AI agent, reply", "Fares Hosni (prompt: Mariam)"),
    ("02", "WhatsApp input", "Called by Main", "Voice and image to text, with fallback", "Fares Hosni"),
    ("03", "Buffer 15s", "Called by Main", "Merge back-to-back messages", "Fares Hosni"),
    ("04", "log_food", "AI tool", "Calories/protein from Foods, compare with plan, write FoodLog, day totals", "Rana"),
    ("05", "save_note", "AI tool", "Write a coach note in Notes", "Rana"),
    ("06", "Workout form", "Client opens link", "Multi-page workout logging into WorkoutLog", "Malak"),
    ("07", "Measure form", "Client opens link", "Weight, measures, photo; before/after card", "Malak"),
    ("08", "VYRON links", "Link preview / tap", "Branded preview page that redirects to the form", "Fares Hosni"),
    ("09", "Clients 9PM", "Daily 9:00 PM", "Reminder only when something is missing", "Amr"),
    ("10", "Coach report 11:55PM", "Daily 11:55 PM", "Prioritised coach report and Daily rows", "Amr"),
    ("11", "Coach summary", "Coach sends a number", "Week summary and last 3 photos", "Rana"),
    ("12", "Dashboard", "Coach opens page", "Serves the dashboard with sheet data", "Fares Hosni"),
    ("13", "VYRON Error Alert", "Any workflow fails", "WhatsApp alert with the error", "Fares Hosni"),
    ("14", "VYRON public pages", "Public URL", "Home and Privacy pages for the Google app", "Fares Hosni"),
], [0.35, 1.35, 1.2, 2.3, 1.1], size=9)
para(doc, "The Google Sheet that all workflows read and write was designed by Fares Khattab (section 8).", size=10, color=GREY)

# ---------------------------------------------------------------- 8 data
doc.add_heading("8. Data structure", level=1)
doc.add_heading("8.1 Storage choice", level=2)
para(doc, "VYRON stores operational data in **one Google Sheet** — a non-relational, table-per-entity design. A spreadsheet was "
          "chosen because the coach can read and edit it directly, which removes the need for an admin panel. Every tab is shared "
          "by all clients and every row carries the client's `phone`, which acts as the key that links the tabs. Adding a client "
          "means adding one row to `Clients` plus their plan rows.")
callout(doc, "The project does not use CSV or machine-learning datasets. Data is entered by the coach (plans and foods) or "
             "generated by the bot (logs, notes, daily summaries). A demo dataset of 6 demo clients and 8 weeks "
             "(336 `Daily` rows, marked `source = DEMO`) is kept for presentations and is filtered separately on the dashboard.")
doc.add_heading("8.2 Tabs", level=2)
table(doc, ["Tab", "Written by", "Main columns", "Read by"], [
    ("Clients", "Coach", "`phone`, name, daily_calories, start_date, plan_kcal_auto, days_per_week", "All workflows"),
    ("Foods", "Coach", "`food`, unit, kcal_per_unit, protein_g, carbs_g, fat_g", "log_food, Main, report, summary"),
    ("MealPlan", "Coach", "`phone`, meal_no, meal_name, food, qty, kcal_auto", "log_food, Main, reminder, report, summary"),
    ("WorkoutPlan", "Coach", "`phone`, workout, exercise, sets, reps_min, reps_max, video_link", "Workout form, reminder, report, summary"),
    ("FoodLog", "log_food", "date, `phone`, meal_no, food, qty, kcal, protein_g, carbs_g, fat_g, type, note", "Main, reminder, report, summary"),
    ("WorkoutLog", "Workout form", "date, `phone`, exercise, set_no, reps, weight_kg, workout, note", "Forms, reminder, report, summary, dashboard"),
    ("Measurements", "Measure form", "`phone`, photo_no, date, weight_kg, height_cm, waist/chest/arm/thigh_cm, photo_link", "Measure form, reminder, report, summary"),
    ("Notes", "save_note, log_food, report", "date, `phone`, type, note, level", "Report, summary, coach"),
    ("Daily", "Coach report", "key, date, `phone`, name, source, plan/eaten kcal & protein, meals planned/logged, workout_done, weight_kg, attention", "Dashboard"),
    ("ClientView", "Formulas", "Pick a client and see all their data", "Coach"),
], [1.0, 1.05, 3.0, 1.25], size=8.5)
doc.add_heading("8.3 Relationships", level=2)
bullets(doc, [
    "`Clients.phone` 1 → many `MealPlan`, `WorkoutPlan`, `FoodLog`, `WorkoutLog`, `Measurements`, `Notes`, `Daily` rows.",
    "`MealPlan.food` and `FoodLog.food` → `Foods.food` (exact name match). Unknown names are never logged; they become `missing_food` notes.",
    "`WorkoutLog.exercise` → `WorkoutPlan.exercise` for the same phone and workout.",
    "`Measurements.photo_link` → a file in the private Drive folder; `photo_no` increases per client.",
])
image(doc, "assets/diagrams/6-data-map.png", CONTENT_W, "Figure 5 — Sheet map: columns, writers and readers of each tab.")
doc.add_heading("8.4 Data flow", level=2)
table(doc, ["Stage", "How"], [
    ("Collected", "Coach types plans and foods into the sheet; clients send WhatsApp messages and submit forms."),
    ("Processed", "n8n converts voice/images to text, the agent extracts foods and quantities, and code computes kcal = qty × kcal_per_unit and protein = qty × protein_g."),
    ("Stored", "Rows are appended to FoodLog, WorkoutLog, Measurements and Notes; photos go to Drive; one Daily row per client per night."),
    ("Accessed", "The agent reads today's plan and log for every reply; scheduled workflows read the whole day or week; the dashboard reads Daily and WorkoutLog."),
], [1.1, 5.2])
doc.add_heading("8.5 Data rules", level=2)
bullets(doc, [
    "Phones are stored as text in international format without `+` (e.g. `2010XXXXXXXX`).",
    "Quantities use the unit of `Foods`: units for items (eggs, loaves) and multiples of 100 g for weighed foods (150 g = 1.5).",
    "Formula columns (`kcal_auto`, `plan_kcal_auto`) are calculated by the sheet and never typed.",
    "Columns are colour-coded: green = coach fills, blue = bot writes, grey = formulas.",
])

# ---------------------------------------------------------------- 9 implementation
doc.add_heading("9. Implementation", level=1)
doc.add_heading("9.1 Technologies", level=2)
table(doc, ["Category", "Used", "Purpose"], [
    ("Automation platform", "n8n 2.x (self-hosted, Docker)", "All workflows, AI agent, forms, schedules, webhooks"),
    ("Messaging", "Evolution API (Docker)", "WhatsApp send/receive"),
    ("Data", "Google Sheets API, Google Drive API", "Database and photo storage"),
    ("AI", "OpenRouter (chat model, ElevenLabs Scribe transcription, vision fallback), Google Gemini", "Understanding messages, voice to text, image description"),
    ("Languages", "JavaScript (n8n expressions), HTML, CSS, Python (build tools)", "Logic inside nodes, dashboard and form styling, documentation tooling"),
    ("Front end", "Chart.js 4 in a single HTML page; n8n Form Trigger with custom CSS", "Dashboard and forms"),
    ("Networking", "ngrok (static domain)", "Public HTTPS for forms and pages"),
    ("Version control", "Git and GitHub", "Source, exports and documentation"),
], [1.35, 2.45, 2.5], size=9)
doc.add_heading("9.2 AI agent", level=2)
para(doc, "The agent is an n8n AI Agent node with a chat model from OpenRouter, a window memory of the last 10 messages per "
          "client, and two tools. Its system prompt (written by Mariam) receives the client's name, the time, today's plan, "
          "today's log, the `Foods` list and today's totals, and defines the rules:")
bullets(doc, [
    "Identify the meal by name, otherwise the first meal of the plan not yet logged today.",
    "Require a quantity for every food, in grams or in the unit of `Foods`; never guess.",
    "For a photo description, list what is visible and ask for quantities before logging.",
    "Call `log_food` once per meal when everything is clear; send unknown foods to `save_note` as `missing_food`.",
    "Take every number from the tool result or from the pre-computed totals; never calculate.",
    "Route pain, special days and coach-only questions to `save_note`; never claim the coach has been notified directly.",
    "Use the placeholders `[WORKOUT_LINK]` and `[MEASURE_LINK]` instead of writing links.",
])
doc.add_heading("9.3 Calorie calculation (log_food)", level=2)
para(doc, "For each eaten item: `kcal = qty × kcal_per_unit` and `protein = qty × protein_g`, both from `Foods`. The meal total is "
          "compared with the planned meal: within ±10% → **close**; below → **less** (with the missing foods); above → **more**. "
          "The tool writes the rows to `FoodLog`, writes a note when needed, and returns the day totals after logging so the "
          "agent can answer \"how much is left?\" correctly in the same reply.")
doc.add_heading("9.4 Media handling", level=2)
bullets(doc, [
    "**Images:** Gemini describes the photo; if it fails, the image is re-attached and sent to a vision model on OpenRouter.",
    "**Voice notes:** transcribed through OpenRouter (ElevenLabs Scribe). This is a paid call per voice note.",
    "If both fail, the agent receives a short marker and asks the client to type the message.",
])
doc.add_heading("9.5 Forms", level=2)
image(doc, "assets/diagrams/3-forms.png", 5.4, "Figure 6 — Workout form and Measure form logic.")
bullets(doc, [
    "Both forms check that the phone belongs to a client and stop politely otherwise.",
    "The workout form shows the week's workouts with a check mark on those already done this week, one page per exercise (rep range and video), and a review page that can jump back to any exercise.",
    "Before saving, both forms check again that nothing was saved today and that the link is less than one day old.",
    "The measure form uploads the photo to Drive and, when an earlier photo exists, builds a before/after card with n8n's Edit Image node (rotate, crop, place side by side, add weight difference) and sends it on WhatsApp.",
    "Links go through the **VYRON links** page, which gives WhatsApp a branded preview image and then redirects to the form.",
])
image(doc, "submission/presentation/build/img/form-workout.png", 3.2, "Figure 7 — Workout form page (dark theme).")
doc.add_heading("9.6 Reminders, report and summary", level=2)
bullets(doc, [
    "**9 PM reminder:** sent only if meals are missing today, the client is behind on weekly workouts, or it is Friday and no weight was recorded this week.",
    "**11:55 PM report:** for each client compares eaten vs planned calories and protein (±10%), meals logged, workouts done this week and today's notes; clients with red notes or a warning come first. One row per client is written to `Daily`.",
    "**Coach summary:** the coach sends a number in any format (`010…`, `+20…`, Arabic digits) and receives the week since Saturday plus the last 3 photos.",
])
images_row(doc, [("submission/presentation/build/img/chat-report.png", 2.9, "Nightly coach report"),
                 ("submission/presentation/build/img/chat-summary.png", 2.9, "Client summary for the coach")],
           "Figure 8 — Illustrative messages with demo data.")
doc.add_heading("9.7 Dashboard", level=2)
para(doc, "A single HTML page served by the Dashboard workflow behind basic authentication. It reads `Daily` and `WorkoutLog`, "
          "filters by data source (demo / real) and period, and shows:")
bullets(doc, [
    "**All clients:** number of clients, food adherence score, protein %, workouts %, meal logging %, a colour-coded table (≥90 green, 70–89 yellow, <70 red) and a \"who needs follow-up\" chart.",
    "**One client:** weight trend, calories and protein vs plan by week, weight progression per exercise, workouts per week, and a status per lift: increasing, ready to increase (same weight for 3 sessions with an average of 10 reps or more), flat, or below the best weight.",
])
image(doc, "dashboard/screenshots/all-clients.png", CONTENT_W, "Figure 9 — Dashboard, all clients (demo data).")
doc.add_heading("9.8 Error handling", level=2)
bullets(doc, [
    "Every workflow uses **VYRON Error Alert** as its error workflow; a failure sends a WhatsApp message with the workflow and error.",
    "Paid fallbacks only run when the free option fails; failing sends are set to continue so one bad number does not stop a batch.",
    "Sheet reads that may return nothing are guarded so empty days do not break the report.",
])

# ---------------------------------------------------------------- 10 security
doc.add_heading("10. Security and privacy", level=1)
table(doc, ["Risk", "Control"], [
    ("Strangers messaging the bot", "Numbers not in `Clients` receive no reply; coach commands are accepted only from the coach number."),
    ("Someone else's form link", "Forms validate the client, expire after one day and refuse duplicate saves. A secret code per link is planned (section 13)."),
    ("Dashboard exposure", "Basic authentication; data source filter keeps demo and real data apart."),
    ("Health advice liability", "The agent never gives medical, injury or supplement advice; such questions become notes for the coach."),
    ("Photo privacy", "Photos are stored in a private Drive folder and sent only to the client who uploaded them."),
    ("Secrets", "API keys and passwords live in n8n credentials; exported workflows and documentation contain placeholders only."),
], [1.8, 4.5])

# ---------------------------------------------------------------- 11 testing
doc.add_heading("11. Testing", level=1)
table(doc, ["Phase", "What was done"], [
    ("Unit", "Each workflow was run on its own in n8n with test data and its output checked node by node."),
    ("Integration", "The full journey on WhatsApp: text, voice and photo meals, plan questions, notes, both forms, the before/after card, the 9 PM reminder and the 11:55 PM report."),
    ("Edge cases", "Fast back-to-back messages, unknown foods, a form submitted twice, and the AI model failing."),
], [1.1, 5.2])
doc.add_heading("11.1 Test cases", level=2)
table(doc, ["Case", "Expected", "Result"], [
    ("Six messages sent within seconds", "Merged into one agent run", "Passed"),
    ("Meal with clear quantities", "Logged; reply close / less / more with numbers from the tool", "Passed"),
    ("\"How much is left?\" after logging a meal", "Totals include the meal just logged", "Passed (after a fix)"),
    ("Food not in `Foods`", "Not logged; `missing_food` note for the coach", "Passed"),
    ("\"My knee hurts\"", "Red note; advice to rest and see a doctor", "Passed"),
    ("Supplement question", "No advice; question saved for the coach", "Passed"),
    ("Photo of a meal", "Lists the foods and asks for quantities", "Passed"),
    ("Workout form opened twice the same day", "Second save refused", "Passed"),
    ("Image model fails", "Fallback model describes the image", "Passed"),
    ("Coach report with notes", "Notes shown, red first", "Passed"),
], [2.3, 2.9, 1.1], size=9)
callout(doc, "**Not done yet:** a pilot week with real clients. No user feedback has been collected; the pilot is the first "
             "step of the next version (section 13). One known open behaviour: when a client repeats a meal that is already "
             "logged, the bot may not ask whether it is an addition — this is planned with the \"edit a meal\" feature.",
        fill="FFF8E1", line="D7B119")

# ---------------------------------------------------------------- 12 deployment
doc.add_heading("12. Deployment and setup", level=1)
para(doc, "The current deployment runs on the team leader's laptop with Docker Desktop. Steps to reproduce it:")
steps(doc, [
    "Run n8n and Evolution API in Docker, and start ngrok on a static domain pointing to n8n.",
    "Connect a WhatsApp number to Evolution API and point its webhook to the `Main` workflow.",
    "Create the Google Sheet with the tabs in section 8, a private Drive folder for photos, and upload the link-preview image.",
    "Create the credentials in n8n: Google Sheets (service account), Google Drive (OAuth2), OpenRouter, Google Gemini, Evolution API and basic auth for the dashboard.",
    "Import the 14 JSON files from `workflows/` (sub-workflows first), re-select sub-workflows and credentials, and set the error workflow.",
    "Replace the placeholders (domain, sheet ID, Drive IDs, instance name, coach number) listed in `workflows/README.md`, then publish.",
    "Copy `dashboard/index.html` into the n8n files folder as the dashboard page.",
])
callout(doc, "Because the system runs on a laptop, the bot, forms and dashboard are available only while the laptop, Docker and "
             "ngrok are running. Moving to a server is part of the next version.")

# ---------------------------------------------------------------- 13 limitations
doc.add_heading("13. Limitations and future work", level=1)
table(doc, ["Next step", "Why"], [
    ("Pilot with real clients", "Validate the flow and collect feedback from a coach and real clients."),
    ("Move to a server", "Run 24/7 without depending on the laptop and ngrok."),
    ("Secure links", "Add a secret code to every form link so a phone number alone cannot open someone's form."),
    ("Edit a meal", "Let clients correct or remove a logged meal, and ask \"addition or the same?\" for repeated meals."),
    ("One-tap workout", "Choose today's workout with one tap from the link page instead of a form page and Next."),
    ("Smarter progress", "Use each exercise's real rep range from `WorkoutPlan` for \"ready to increase\" instead of a fixed 10 reps."),
], [1.7, 4.6])
para(doc, "Other limits to note: Google Sheets is suitable for one coach and tens of clients, not thousands; WhatsApp access "
          "is through Evolution API (WhatsApp Web), and the official WhatsApp Business Platform would be the choice for a "
          "commercial launch; each voice note has a small transcription cost.")

# ---------------------------------------------------------------- 14 team
doc.add_heading("14. Project management", level=1)
doc.add_heading("14.1 Team and roles", level=2)
table(doc, ["Member", "Role", "Responsibilities"], TEAM, [1.7, 1.45, 3.15], size=9)
para(doc, "Each member owned a part of the system, and the parts were integrated into one n8n instance run by the team leader. "
          "In the presentation the members speak in the order a message travels through the system.", size=10)
doc.add_heading("14.2 Timeline", level=2)
para(doc, "The project took about one month:")
table(doc, ["Period", "Work"], [
    ("Week 1", "Planning and Google Sheet design"),
    ("Week 2", "Main flow, AI agent and tools"),
    ("Week 3", "Forms, reminder and coach report"),
    ("Week 4", "Dashboard, testing and documentation"),
], [1.2, 5.1])
doc.add_heading("14.3 Deliverables", level=2)
table(doc, ["Deliverable", "Where"], [
    ("Source code (14 workflow exports, dashboard, form styles, tools)", "GitHub repository and source ZIP"),
    ("Project documentation (this document) and project description", "Submission package"),
    ("Coach guide, client guide, user flow & architecture (Arabic, Markdown and PDF)", "`docs/` in the repository"),
    ("Diagrams and brand assets", "`assets/` in the repository"),
    ("Final presentation and video demo", "Submission package"),
    ("Live application", LIVE),
], [3.6, 2.7])

# ---------------------------------------------------------------- 15 conclusion
doc.add_heading("15. Conclusion", level=1)
para(doc, "VYRON shows that the daily follow-up of an online coach can be automated with a low-code platform without taking "
          "decisions away from the coach. Clients keep using WhatsApp in their own dialect, the coach keeps the plan in a "
          "spreadsheet, and n8n connects the two: AI is used only where language must be understood, while every number comes "
          "from code and the coach's own data. The next milestone is a pilot with real clients on a server.")

# ---------------------------------------------------------------- references
doc.add_heading("References", level=1)
for name, url in [("n8n documentation", "https://docs.n8n.io"), ("Evolution API", "https://github.com/EvolutionAPI/evolution-api"),
                  ("Google Sheets API", "https://developers.google.com/sheets/api"), ("Google Drive API", "https://developers.google.com/drive/api"),
                  ("OpenRouter documentation", "https://openrouter.ai/docs"), ("Gemini API", "https://ai.google.dev/gemini-api/docs"),
                  ("ngrok documentation", "https://ngrok.com/docs"), ("VYRON repository", GITHUB)]:
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(name + ": ")
    hyperlink(p, url, url)

# ---------------------------------------------------------------- appendices
page_break(doc)
doc.add_heading("Appendix A — Conversation examples", level=1)
para(doc, "Illustrative screens built with demo data (no real client conversations).", size=10, color=GREY)
images_row(doc, [("submission/presentation/build/img/chat-client.png", 2.4, "Client: meals, voice, pain note, workout link"),
                 ("submission/presentation/build/img/chat-reminder.png", 2.9, "9 PM reminder")],
           "Figure 10 — Client side.")
doc.add_heading("Appendix B — Dashboard, one client", level=1)
image(doc, "dashboard/screenshots/one-client.png", 5.0, "Figure 11 — Dashboard, one client (demo data).")
doc.add_heading("Appendix C — Repository layout", level=1)
table(doc, ["Folder", "Content"], [
    ("workflows/", "14 cleaned n8n exports and the import guide"),
    ("docs/", "Coach guide, client guide, user flow, demo script; PDFs in docs/pdf"),
    ("dashboard/", "Dashboard page and screenshots"),
    ("forms/", "Custom CSS for the forms"),
    ("assets/", "Logo, link-preview image and diagrams"),
    ("tools/", "Scripts that build diagrams, logo, PDFs and the cleaned exports"),
    ("ROADMAP.md, TODO.md", "Next version and open items"),
], [1.6, 4.7])

out = os.path.join(ROOT, "submission", "docs", "VYRON_Documentation.docx")
doc.save(out)
print("saved", out)
