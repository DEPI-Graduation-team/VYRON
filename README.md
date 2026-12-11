<p align="center">
  <img src="assets/brand/vyron-og.jpg" alt="VYRON" width="720">
</p>

<p align="center">
  <b>A WhatsApp coaching assistant that follows up with gym clients for their coach.</b><br>
  Built with n8n · Evolution API · Google Sheets · OpenAI · OpenRouter
</p>

<p align="center">
  <a href="https://depi-graduation-team.github.io/VYRON/"><b>Live demo site</b></a> ·
  <a href="https://depi-graduation-team.github.io/VYRON/vyron-demo.mp4"><b>Video demo (3:28)</b></a>
</p>

<p align="center">
  <a href="docs/pdf/COACH_GUIDE.pdf">Coach guide (PDF)</a> ·
  <a href="docs/pdf/CLIENT_GUIDE.pdf">Client guide (PDF)</a> ·
  <a href="docs/pdf/USER_FLOW.pdf">User flow &amp; architecture (PDF)</a> ·
  <a href="workflows">n8n workflows</a>
</p>

---

<div dir="rtl">

**VYRON** بوت واتساب بيتابع عملاء المدرب طول اليوم: أكلوا إيه، اتمرنوا ولا لأ، ووزنهم ماشي إزاي. العميل بيكلّم البوت عادي بالنص أو الفويس أو الصورة، والبوت بيسجّل ويحسب ويفكّر. والمدرب بيوصله تقرير واحد كل ليلة، وداشبورد يشوف منها مين محتاج اهتمام.

</div>

## The problem

An online coach with 20–40 clients cannot ask every one of them, every day, what they ate and whether they trained. Either the coach spends the day in chats, or clients drift without anyone noticing.

## What VYRON does

| For the client | For the coach |
|---|---|
| Logs meals by **text, voice note or photo**. Calories are computed by code from the `Foods` table, never guessed by the AI. | Writes the plan once in a Google Sheet. That's the whole "admin panel". |
| Gets instant feedback: on plan / missing X kcal and which foods / over by Y. | Gets **one report at 11:55 PM**: who needs attention first, plus today's notes (🚨 pain, questions, missing foods). |
| Asks "how much is left today?" or "what's for lunch?" and gets answers from the plan. | Sends a client's number to the bot and gets the week summary + last 3 progress photos. |
| Logs workouts in a **form** (weight and reps per set, video per exercise). | Opens a **dashboard**: all clients, or one client's weight, food and per-lift status (📈 ⏫ ➖ 📉). |
| Logs weight and a photo, and receives a **before/after card**. | Never gets asked medical or supplement questions by the bot. Those become notes for the coach. |
| Gets a 9 PM reminder **only** when something is missing. | |

The bot only answers numbers listed in the sheet, and it never changes the plan.

## Coach dashboard

A single page served by n8n from the `Daily` and `WorkoutLog` tabs (shown here with demo data).

| All clients | One client |
|---|---|
| ![All clients](dashboard/screenshots/all-clients.png) | ![One client](dashboard/screenshots/one-client.png) |

## Architecture

![Architecture](assets/diagrams/1-architecture.png)

Everything runs on one laptop in Docker: **n8n** (14 workflows + an AI agent), **Evolution API** (WhatsApp gateway) and **ngrok** (public link for the forms). Google Sheets is the database, Google Drive stores progress photos, and AI is called only where language understanding is needed.

More diagrams: [message journey](assets/diagrams/2-message-journey.png) · [forms](assets/diagrams/3-forms.png) · [coach journey](assets/diagrams/4-coach-journey.png) · [daily cycle](assets/diagrams/5-daily-cycle.png) · [sheet map](assets/diagrams/6-data-map.png)

### Design decisions

- **The AI understands, the code calculates.** The agent extracts *what* and *how much*; the `log_food` tool computes calories and protein from the `Foods` table and compares them with the planned meal (±10%). If the quantity is unclear, the bot asks instead of guessing.
- **Google Sheets instead of a database.** The coach already knows sheets. Every tab is shared and keyed by phone number, so adding a client is one row.
- **Forms for workouts and measurements.** Sets × reps × weight is too much structure for a chat message; forms put each number in its own field and allow photo upload.
- **15-second buffer.** Messages sent back-to-back are merged into one agent run.
- **Fallbacks.** The agent runs on OpenAI gpt-6-luna and switches to the same model through OpenRouter if OpenAI fails. If a voice note or a photo can't be read, the bot carries on and tells the client it couldn't transcribe the voice note or describe the photo. Any failing workflow sends a WhatsApp alert.
- **Template progress card, not generative AI.** n8n's Edit Image builds the before/after card with the real photos and numbers, so the body is never altered.

## Repository layout

```
├── workflows/     14 n8n workflows (cleaned JSON exports) + import guide
├── docs/          guides in Markdown and the demo script
│   ├── pdf/       the three guides as PDF
│   └── prompts/   the AI agent and photo-description prompts
├── dashboard/     coach dashboard (single HTML page served by n8n)
├── forms/         custom CSS for the n8n forms
├── assets/
│   ├── brand/     logo and link-preview image
│   └── diagrams/  architecture and flow diagrams
├── tools/         export_clean.py: cleans n8n exports before they are pushed
├── submission/    DEPI graduation deliverables: presentation, documentation, video, infographic, demo site
├── ROADMAP.md     next version
└── TODO.md        open items
```

## Documentation

| Document | Who it's for |
|---|---|
| [Coach guide](docs/COACH_GUIDE.md) · [PDF](docs/pdf/COACH_GUIDE.pdf) | The coach: daily routine, sheet tabs, adding a client, reading the report, dashboard |
| [Client guide](docs/CLIENT_GUIDE.md) · [PDF](docs/pdf/CLIENT_GUIDE.pdf) | Clients: logging food, forms, notes for the coach |
| [User flow & architecture](docs/USER_FLOW.md) · [PDF](docs/pdf/USER_FLOW.pdf) | Everyone: diagrams and what each workflow does |
| [Demo script](docs/DEMO.md) | Presenting the project |
| [Workflows](workflows/README.md) | Developers: importing and configuring the n8n workflows |
| [Project documentation (PDF)](submission/docs/VYRON_Documentation.pdf) · [Project description (PDF)](submission/docs/VYRON_Project_Description.pdf) | DEPI committee: the full graduation report and a 2-page summary |
| [Final presentation](submission/presentation/VYRON_Final_Presentation.pptx) | DEPI committee: the defense slides |
| [Infographic](submission/infographic/VYRON_infographic.png) | Everyone: the whole project on one page |
| [AI prompts](docs/prompts/) | Developers: the agent's system prompt and the photo-description prompt |

## Tech stack

| Part | Used for |
|---|---|
| [n8n](https://n8n.io) | All logic: agent, tools, forms, schedules, dashboard |
| [Evolution API](https://github.com/EvolutionAPI/evolution-api) | Sending and receiving WhatsApp messages |
| Google Sheets / Drive | Data and progress photos |
| OpenAI | Agent model (gpt-6-luna) |
| OpenRouter | Backup agent model (same gpt-6-luna), voice transcription (ElevenLabs Scribe v2), food photos (DeepSeek v4.1 flash) |
| ngrok | Public HTTPS link for the forms |

## Roadmap

See [ROADMAP.md](ROADMAP.md): data-driven "ready to increase" status, a secret code in form links, editing a logged meal, and one-tap workout selection.
