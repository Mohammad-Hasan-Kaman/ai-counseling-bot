# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-20

### Changed

- Moved the bot from the Bale messenger to Telegram: the Bot API base URL
  is now Telegram's default, Excel download links point at
  `api.telegram.org`, bold markers use Telegram's legacy-Markdown single
  asterisk, and README/branding say Telegram (token from @BotFather).
  The project banner now carries the Telegram badge instead of Bale.

### Fixed

- Dynamic names (user, counselor, center) are escaped for Telegram legacy
  Markdown so a stray `*`, `_` or backtick in data can no longer make
  Telegram reject a message; broadcast now honours Telegram flood-control
  (`RetryAfter`) instead of counting the recipient as failed; Excel export
  neutralises formula injection from user-typed text; the crawl report is
  sent with Markdown parsing; README Python floor corrected to 3.10+;
  `/cancel_broadcast` is escaped in Markdown messages so Telegram no
  longer rejects the admin menu and the broadcast prompt.

## [1.0.0] - 2026-10-06

### Added

- AI counselor matching engine with spiral scoring, clinical triage and feedback
  learning.
- GHQ-28 wellbeing screening (28 questions) with a scored interpretation.
- Guided intake flow that recognises returning visitors.
- Scheduled appointment-availability crawler on a 2-hour interval, with a proxy
  fallback.
- In-bot admin panel with statistics, Excel export and hot-reload of counselor
  data.
- Bale messenger bot handling (long polling) and the public release of the
  source tree.
