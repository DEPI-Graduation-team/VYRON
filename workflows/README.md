# n8n workflows

Clean exports of the 14 VYRON workflows (n8n 2.x). Credentials are **not** included (n8n never exports secrets), and private values were replaced with placeholders by [`tools/export_clean.py`](../tools/export_clean.py).

| File | Workflow | Runs when | Does |
|---|---|---|---|
| `01-main.json` | Main | Every WhatsApp message | Checks the number is in `Clients`, routes coach vs client, runs the AI agent and replies |
| `02-whatsapp-input.json` | WhatsApp input | Called by Main | Turns voice notes into text (ElevenLabs Scribe v2) and food photos into a list of foods and amounts (DeepSeek v4.1 flash), both through OpenRouter |
| `03-buffer-15s.json` | Buffer 15s | Called by Main | Merges messages sent back-to-back into one agent run |
| `04-log-food.json` | log_food | AI tool | Computes calories/protein from `Foods`, compares with the plan, writes `FoodLog`, returns day totals |
| `05-save-note.json` | save_note | AI tool | Writes a note for the coach in `Notes` |
| `06-workout-form.json` | Workout form | Client opens the link | One page per exercise, review page, writes `WorkoutLog` |
| `07-measure-form.json` | Measure form | Client opens the link | Weight, tape measures and photo; uploads to Drive; sends a before/after card |
| `08-vyron-links.json` | VYRON links | Link preview / client taps the link | Page with the VYRON preview image that redirects to the form |
| `09-clients-9pm.json` | Clients 9PM | Daily 9 PM | Reminder only for clients missing something |
| `10-coach-report-1155pm.json` | Coach report 11:55PM | Daily 11:55 PM | Coach report and one `Daily` row per client |
| `11-coach-summary.json` | Coach summary | Coach sends a client number | Week summary and last 3 photos |
| `12-dashboard.json` | Dashboard | Coach opens the page | Serves the dashboard with `Daily` and `WorkoutLog` data |
| `13-error-alert.json` | VYRON Error Alert | Any workflow fails | WhatsApp message with the error |
| `14-public-pages.json` | VYRON public pages | Google app verification | Home and Privacy pages |

## Import

1. In n8n: **Workflows → Import from file**, one file at a time, starting with the sub-workflows (02–05) and ending with `01-main.json`.
2. Create the credentials and select them in each node:
   - Google Sheets (service account), Google Drive (OAuth2)
   - OpenAI, OpenRouter
   - Evolution API
   - Basic auth for the dashboard webhook
3. Re-select the sub-workflow in every **Execute Workflow** / **Call Workflow tool** node (IDs change on import).
4. Set **VYRON Error Alert** as the error workflow in each workflow's settings.
5. Replace the placeholders below, then publish.

| Placeholder | Put here |
|---|---|
| `YOUR-DOMAIN.ngrok-free.dev` | Your public n8n domain |
| `YOUR_SHEET_ID` | The Google Sheet ID |
| `YOUR_DRIVE_FOLDER_ID` | Drive folder for progress photos |
| `YOUR_LINK_IMAGE_FILE_ID` | Drive file of the link-preview image ([`assets/brand/vyron-og.jpg`](../assets/brand/vyron-og.jpg)) |
| `YOUR_INSTANCE` | Evolution API instance name |
| `201000000002` | Coach WhatsApp number (Main → `Coach?`); it also receives the nightly report and error alerts |

The dashboard page itself is [`dashboard/index.html`](../dashboard/index.html). Copy it to `/home/node/.n8n-files/vyron-dashboard.html` inside the n8n container.
