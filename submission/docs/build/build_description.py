"""Builds submission/docs/VYRON_Project_Description.docx (English). Run: python submission/docs/build/build_description.py"""
import os
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx_helpers import ROOT, GREEN, BLUE, GREY, new_document, para, bullets, table, image, callout, hyperlink

GITHUB = "https://github.com/DEPI-Graduation-team/VYRON"
doc = new_document("VYRON — Project Description  ·  Team 244")
doc.sections[0].different_first_page_header_footer = False

image(doc, "assets/brand/vyron-og.jpg", 3.6)
para(doc, "VYRON — WhatsApp Coaching Assistant", style="Title", align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
para(doc, "Track: AI & Data Science — AI Automation Workflow with N8N Professional  ·  Team ID: 244  ·  Mentor: Marwan Ahmed",
     size=10, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)

doc.add_heading("Overview", level=2)
para(doc, "VYRON is a WhatsApp assistant that follows up with gym clients on behalf of their coach. Clients log meals by text, "
          "voice note or photo in Egyptian Arabic, log workouts and measurements through short forms, and get instant feedback "
          "against their plan. The coach receives one prioritised report every night, a summary of any client on request, and a "
          "dashboard of trends. It is built entirely in n8n (14 workflows) with Evolution API, Google Sheets, Google Drive, "
          "OpenRouter and Google Gemini.")
callout(doc, "**VYRON follows up. The coach decides.**")

doc.add_heading("Problem", level=2)
para(doc, "An online coach with 20–40 clients cannot ask each of them every day what they ate and whether they trained. "
          "Follow-up either eats the coach's day or stops, and clients drift from the plan without anyone noticing.")

doc.add_heading("Solution", level=2)
bullets(doc, [
    "**Logging in the client's own words** — text, voice or photo on WhatsApp; no app to install.",
    "**The AI understands. The code calculates.** Calories and protein come from the coach's `Foods` table (quantity × value per unit), compared with the planned meal (±10%). The AI never guesses a quantity; it asks.",
    "**Structured forms** for workouts (sets, reps, weight, exercise video) and measurements (weight, tape measures, progress photo with a before/after card).",
    "**Coach-first output** — a 9 PM reminder only when something is missing, an 11:55 PM report sorted by who needs attention, notes for pain or questions, and a dashboard.",
    "**Safe by design** — replies only to registered clients, never changes the plan, never gives medical or supplement advice.",
])

doc.add_heading("Users", level=2)
table(doc, ["User", "What they get"], [
    ("Coach", "One nightly report, client summary on demand, trends dashboard, plans kept in a familiar Google Sheet."),
    ("Client", "Fast logging, instant feedback, answers about the plan, short forms and progress cards."),
], [1.2, 5.1])

doc.add_heading("Technology", level=2)
table(doc, ["Part", "Used for"], [
    ("n8n (Docker)", "All logic: AI agent and tools, forms, schedules, dashboard — 14 workflows"),
    ("Evolution API", "WhatsApp messages"),
    ("Google Sheets / Drive", "Database and progress photos"),
    ("OpenRouter, Google Gemini", "Chat model, voice transcription, image description with fallback"),
    ("ngrok", "Public HTTPS links for forms"),
], [1.8, 4.5])

doc.add_heading("Team", level=2)
table(doc, ["Member", "Contribution"], [
    ("Fares Hosni Abdelaal Elsayed (Team Leader)", "Main workflow, WhatsApp input, buffer, dashboard, VYRON links, error alerts, public pages, infrastructure"),
    ("Mariam Amaneil Danial Georgi", "AI agent system prompt"),
    ("Rana Rabea Ahmed Masoud", "log_food and save_note tools, Coach summary"),
    ("Fares Mahmoud Abdelrahman Khattab", "Google Sheet and data structure"),
    ("Malak Khaled Abo El Magd Ali", "Workout and Measure forms"),
    ("Amr Elsayed Ahmed Elshafey", "9 PM reminder and 11:55 PM coach report"),
], [2.5, 3.8])

doc.add_heading("Links", level=2)
p = doc.add_paragraph(style="List Bullet"); p.add_run("GitHub: "); hyperlink(p, GITHUB, GITHUB)
para(doc, "Live application: https://depi-graduation-team.github.io/VYRON/", style="List Bullet")
para(doc, "Video demo: https://depi-graduation-team.github.io/VYRON/vyron-demo.mp4", style="List Bullet")

out = os.path.join(ROOT, "submission", "docs", "VYRON_Project_Description.docx")
doc.save(out)
print("saved", out)
