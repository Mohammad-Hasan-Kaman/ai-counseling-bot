![ai-counseling-bot banner](assets/banner.jpg)

**Project page:** [AI Counseling Bot on mhkaman.com](https://mhkaman.com/en/projects/ai-counseling-bot/)

### 🌐 Telegram: [@mohaka_programmer](https://t.me/mohaka_programmer)

[![Telegram](https://img.shields.io/badge/Telegram-%40mohaka__programmer-2CA5E0?logo=telegram&logoColor=white)](https://t.me/mohaka_programmer)

---

<p align="center">
  <img src="docs/hero.png" alt="AI Counseling Bot — Telegram bot with a built-in AI matching engine" width="100%">
</p>

<h1 align="center">AI Counseling Bot</h1>

<p align="center">
  <b>An AI counselor-matching assistant for <a href="https://telegram.org">Telegram</a>.</b><br>
  Guided intake → GHQ-28 screening → a self-learning engine ranks the right counselor.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22d3ee?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-34d399?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/platform-Telegram-2CA5E0?style=flat-square" alt="Platform: Telegram">
  <img src="https://img.shields.io/badge/AI-engine%20built--in-fbbf24?style=flat-square" alt="AI engine built in">
  <img src="https://img.shields.io/badge/UI-Persian%20RTL-38bdf8?style=flat-square" alt="Persian RTL UI">
  <a href="https://github.com/Mohammad-Hasan-Kaman/ai-counseling-bot/stargazers"><img src="https://img.shields.io/github/stars/Mohammad-Hasan-Kaman/ai-counseling-bot?style=flat-square&color=0ea5e9" alt="Star this repo"></a>
</p>

<p align="center">
  <a href="#-example-conversation">Example</a> ·
  <a href="#-why-ai">Why AI</a> ·
  <a href="#-highlights">Highlights</a> ·
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-admin-commands">Admin</a> ·
  <a href="#-project-layout">Layout</a>
</p>

---

Users answer a short guided intake, optionally take the **GHQ-28** wellbeing screening, and the
bot's **built-in AI engine** ranks the counselors that fit their situation — gender and branch
preferences, topic, age range, and live appointment availability. Admins manage everything
in-bot: statistics, broadcasts, Excel data export/import, and feedback that trains the engine.

The conversation UI is in Persian (RTL); all code, comments and documentation are in English.

## 💬 Example conversation

<p align="center">
  <img src="docs/conversation.png" alt="Example Persian conversation: intake, GHQ-28 offer, AI recommendation with the reason for the match" width="420">
</p>

Every recommendation comes with a **"why this match"** line — topic fit, age group, and an open
slot the person can actually book.

## 🧠 Why "AI"?

The intelligence is **built into the bot itself** — no external API, no cloud LLM, no
per-message cost, and no user data leaving the machine.

<p align="center">
  <img src="docs/engine.png" alt="Architecture: guided intake and GHQ-28 feed the SpiralMatchEngine, whose feedback loop re-weights future matches" width="100%">
</p>

| Component | What it does |
|---|---|
| **SpiralMatchEngine** | Two-pass ranking: hard filters (gender, branch, age bounds) followed by weighted scoring across topic fit, concept match, and free-appointment count |
| **Concept extraction** | Maps free-text topics/expectations to clinical concepts via an expanded synonym dictionary (Persian/Arabic variants included) |
| **Name normalization** | Fuzzy counselor-name matching (spacing, Arabic/Persian letter variants, nicknames) so user input never has to be exact |
| **Clinical triage** | GHQ-28 screening (28 questions) scored and interpreted for risk level, fed into the ranking |
| **Feedback learning** | Every recommendation and admin rating writes to `ai_knowledge.db`; positive/negative signals re-weight future matches (`/feedback`, `/learning`) |
| **Availability awareness** | A crawler refreshes open-slot counts every 2 hours so the engine prefers counselors the user can actually book |

The engine hot-reloads whenever an admin uploads a new counselors spreadsheet — no restart
needed.

## ✨ Highlights

- **Guided intake flow** — name, phone, age, gender, topic, previous-therapy history,
  expectations, preferred counselor gender, branch preference
- **GHQ-28 screening** — 28-question wellbeing check with scored interpretation and
  risk-aware routing
- **AI recommendations** — ranked counselor shortlist with profile links and
  "why this match" context
- **Availability crawler** — scheduled scrape of the public team page (2-hour interval,
  proxy-fallback + retry logic, lock file against overlapping runs)
- **Admin panel** (`/admin`, password-gated with session timeout)
  - `/stats` — live statistics
  - `/export` — two-sheet Excel export of users and request history
  - `/upload` — replace the counselors spreadsheet; engine reloads automatically
  - `/broadcast` — message all users with a confirmation step
  - `/feedback` / `/learning` — train and inspect the matching engine
  - `/crawl` — trigger the availability crawler on demand
- **Repeat-visitor awareness** — returning users get a welcome-back message
- **Graceful errors** — global error handler, cancellation at any step

## 🚀 Quick start

```bash
git clone https://github.com/Mohammad-Hasan-Kaman/ai-counseling-bot.git
cd ai-counseling-bot
pip install -r requirements.txt

cp .env.example .env    # then edit .env — see below
python main.py
```

> **Counselor data is not in the repo.** On a fresh clone the bot starts
> and answers, but it has no counselors to recommend yet. Load them by
> sending the counselors spreadsheet to the bot with `/upload` (or run
> `excel_to_json.py` on it), and let the crawler generate `mapping.json`
> (name → profile URL) from your team page — see `mapping.example.json`
> for the format. Until then, matching politely reports that no
> counselor was found.

### Configuration (`.env`)

| Variable | Description |
|---|---|
| `BOT_TOKEN` | Telegram bot token (create the bot via @BotFather) |
| `ADMIN_USER_IDS` | Comma-separated Telegram user IDs allowed into the admin panel — find yours with `/myid` |
| `ADMIN_PANEL_PASSWORD` | Password for `/admin` |
| `CENTER_NAME` | Center name shown in bot messages |
| `CENTER_BASE_URL` | Center website base URL (team page is `CENTER_BASE_URL + /team/`) |
| `CENTER_TEAM_URL` | Optional full team-page URL if it differs from the default |

No secret is stored in the code — all credentials are read from the environment.

### Requirements

- Python 3.10+
- `python-telegram-bot` (Telegram Bot API), `httpx`, `APScheduler`,
  `requests`, `beautifulsoup4`, `pandas`, `openpyxl`, `python-dotenv`

## 🛠 Admin commands

| Command | Action |
|---|---|
| `/admin <password>` | Open the admin panel |
| `/logout` | End the admin session |
| `/stats` | System statistics |
| `/export` | Download user data as Excel |
| `/upload` | Upload a new counselors Excel file (hot reload) |
| `/broadcast` | Send a message to every user (with confirm step) |
| `/cancel_broadcast` | Cancel the broadcast flow |
| `/crawl` | Run the availability crawler now |
| `/feedback` | Rate a recommendation to train the engine |
| `/learning` | View current learning weights |
| `/myid` | Get your Telegram user ID |

## 📁 Project layout

```
main.py                 Bot entry point, conversation flows, admin handlers
internal_ai_engine.py   SpiralMatchEngine — matching, triage, feedback learning
ghq_analyzer.py         GHQ-28 questionnaire, scoring and interpretation
user_db.py              SQLite storage for users and request history
admin_tools.py          Excel export and broadcast helpers
crawler.py              Appointment availability scraper (scheduled)
config.py               Paths, scheduler settings, env-based credentials
excel_to_json.py        One-shot converters for the counselors dataset
load_clean.py           Rebuilds the clean counselors database from Excel
build_clean_mapping.py  Builds the name → profile-URL mapping
extract_links_from_html.py  Extracts team profile links from saved HTML
mapping.json            Counselor name → profile URL map (generated locally by the crawler; not committed — see mapping.example.json for the format)
docs/                   Hero, architecture diagram and conversation mockup
assets/                 Project banner (README header and social preview)
tests/                  Offline flow tests (intake, GHQ-28, Excel, Markdown)
```

## 🤝 Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
Not a developer? A ⭐ star on the repo helps others find it.

## ⚠️ Disclaimer

This bot supports — but does not replace — professional care. The GHQ-28 output is a
screening signal, not a medical diagnosis. Counselor matching is advisory; users make the
final choice.

## 📄 License

[MIT](LICENSE)
