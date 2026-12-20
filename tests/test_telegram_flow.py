"""Offline smoke test for the Telegram build.

Drives the intake + GHQ-28 handlers with fake updates (no network, no real
token), checks legacy-Markdown balance on every formatted message, and
exercises Excel export/import. Run from a COPY of the repo: it writes a
local database and sample consultant data.

    python tests/test_telegram_flow.py
"""
import asyncio
import io
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("BOT_TOKEN", "123456:dummy-test-token")
os.environ.setdefault("ADMIN_USER_IDS", "111")
os.environ.setdefault("ADMIN_PANEL_PASSWORD", "test-pass")

import main  # noqa: E402
from admin_tools import export_users_excel  # noqa: E402
from ghq_analyzer import calculate_ghq_scores  # noqa: E402
from openpyxl import Workbook, load_workbook  # noqa: E402

sent = []


class Msg:
    def __init__(self, text=""):
        self.text = text
        self.document = None
        self.reply_to_message = None

    async def reply_text(self, text, **kw):
        sent.append((text, kw.get("parse_mode")))
        return Msg(text)

    async def edit_text(self, text, **kw):
        sent.append((text, kw.get("parse_mode")))
        return Msg(text)


class User:
    id = 111


class Chat:
    id = 111
    type = "private"


class Upd:
    def __init__(self, text):
        self.message = Msg(text)
        self.effective_user = User()
        self.effective_chat = Chat()


class Ctx:
    def __init__(self):
        self.user_data = {}
        self.args = []


def md_ok(text):
    """Legacy Telegram Markdown sanity: balanced *, _, ` and no **."""
    if "**" in text:
        return False
    for ch in "*_`":
        if len(re.findall(r"(?<!\\)" + re.escape(ch), text)) % 2:
            return False
    return True


async def run():
    ctx = Ctx()
    steps = [
        (main.start, "/start", main.NAME),
        (main.name_handler, "کاربر آزمایشی", main.PHONE),
        (main.phone_handler, "09123456789", main.GENDER),
        (main.gender_handler, "خانم", main.AGE),
        (main.age_handler, "۳۰", main.TOPIC),
        (main.topic_handler, "اضطراب و بی‌خوابی", main.PREV_THERAPY),
        (main.prev_therapy_handler, "خیر", main.EXPECTATION),
        (main.expectation_handler, "درمان اضطراب", main.PREFERRED_GENDER),
        (main.preferred_gender_handler, "فرقی ندارد", main.BRANCH),
        (main.branch_handler, "اهمیتی ندارد", main.ASK_GHQ),
        (main.ask_ghq_handler, "بله", main.GHQ_QUESTION),
    ]
    for fn, text, expected in steps:
        state = await fn(Upd(text), ctx)
        assert state == expected, (fn.__name__, state, expected)
    print("intake states OK:", len(steps))

    for i in range(28):
        state = await main.ghq_question_handler(Upd("1"), ctx)
        if i < 27:
            assert state == main.GHQ_QUESTION, (i, state)
    print("GHQ 28 answers OK, final state END:", state)
    scores = calculate_ghq_scores([1] * 28)
    print("GHQ scores all-1:", scores)
    assert scores["total"] == 28

    md = [t for t, pm in sent if pm is not None]
    bad = [t for t in md if not md_ok(t)]
    print(f"markdown messages:{len(md)} bad:{len(bad)}")
    assert not bad, bad[:1]

    data = export_users_excel()
    wb = load_workbook(io.BytesIO(data))
    print("export sheets:", wb.sheetnames, "bytes:", len(data))
    assert len(wb.sheetnames) >= 1

    wb2 = Workbook()
    ws = wb2.active
    headers = [""] * 35
    for c in range(5, 18):
        headers[c] = "اضطراب"
    for c in range(19, 31):
        headers[c] = "بی‌خوابی"
    ws.append(headers)
    ws.append(headers)
    row = [""] * 35
    row[1] = 3
    row[2] = "مشاور نمونه"
    row[3] = "هر دو"
    row[4] = "کارشناسی ارشد"
    row[5] = "اضطراب"
    row[18] = "اضطراب"
    row[32] = "بزرگسال"
    row[34] = "نمونه"
    ws.append(row)
    buf = io.BytesIO()
    wb2.save(buf)
    result = main._process_consultants_excel_sync(buf.getvalue(), 111)
    print("excel import:", result["json_count"], result["db_count"])
    assert result["json_count"] == 1 and result["db_count"] == 1

    # Dynamic text must not break Telegram legacy Markdown
    assert main._md("a*b_c`d[e") == r"a\*b\_c\`d\[e"
    print("markdown escape OK")

    # /cancel_broadcast inside Markdown messages: its underscore must be
    # escaped, or Telegram rejects the whole message (unclosed italic).
    main._admin_sessions[111] = time.time()
    before = len(sent)
    await main._send_admin_menu(Upd("/admin"))
    state = await main.broadcast_entry(Upd("/broadcast"), Ctx())
    assert state == main.BRWAIT_CONTENT, state
    admin_msgs = [t for t, pm in sent[before:] if pm is not None]
    assert len(admin_msgs) == 2, admin_msgs
    for t in admin_msgs:
        assert r"/cancel\_broadcast" in t, t
        assert md_ok(t), t
    print("cancel_broadcast markdown OK:", len(admin_msgs), "messages")

    # Broadcast honours Telegram flood control (RetryAfter) with one retry
    from admin_tools import send_broadcast
    from telegram.error import RetryAfter

    class FlakyBot:
        def __init__(self):
            self.calls = 0

        async def copy_message(self, **kw):
            self.calls += 1
            if self.calls == 1:
                raise RetryAfter(0)

    flaky = FlakyBot()
    res = await send_broadcast(flaky, [111], 111, 1)
    assert res["sent"] == 1 and flaky.calls == 2, res
    print("broadcast RetryAfter OK")

    # Excel export must not turn user-typed text into a live formula
    import sqlite3
    from config import USER_RECORDS_DB
    conn = sqlite3.connect(str(USER_RECORDS_DB))
    conn.execute(
        "INSERT INTO user_requests (telegram_id, full_name, phone, topic, request_number)"
        " VALUES (999, '=SUM(1+1)', '09120000000', '=cmd', 1)"
    )
    conn.commit()
    conn.close()
    wb3 = load_workbook(io.BytesIO(export_users_excel()))
    cells = [c.value for row in wb3.active.iter_rows() for c in row]
    assert "'=SUM(1+1)" in cells and "'=cmd" in cells, cells
    print("excel formula-injection guard OK")

    for k in list(os.environ):
        if "proxy" in k.lower():
            del os.environ[k]
    from telegram import Bot

    bot = Bot("123456:dummy-test-token")
    print("bot base_url:", bot.base_url)
    assert "api.telegram.org" in bot.base_url
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
