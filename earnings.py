#!/usr/bin/env python3
"""earnings-calendar: generate an earnings calendar for a watchlist.

Reads tickers from watchlist.txt, queries the Nasdaq earnings calendar
public endpoint (unofficial, no API key) once per day for the next 30
days, and writes:

  - calendar.md   events grouped by week (Markdown)
  - earnings.ics  iCalendar file with all-day events and a reminder
                  3 days before each event
  - reminder.md   only when an event falls within the next 3 days
                  (used by the optional Issue step in the workflow)

Dates are tentative: companies reschedule earnings, so always confirm
on the company's investor-relations page.

Facts only: no ratings, no forecasts, no action suggestions.
Standard library only.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WATCHLIST = os.path.join(BASE_DIR, "watchlist.txt")
CALENDAR_MD = os.path.join(BASE_DIR, "calendar.md")
EARNINGS_ICS = os.path.join(BASE_DIR, "earnings.ics")
REMINDER_MD = os.path.join(BASE_DIR, "reminder.md")

NY = ZoneInfo("America/New_York")
WINDOW_DAYS = 30
REMINDER_WITHIN_DAYS = 3
FETCH_SLEEP_SECONDS = 0.35

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
API_URL = "https://api.nasdaq.com/api/calendar/earnings?date={day}"

TIME_LABELS = {
    "time-pre-market": "Before market open",
    "time-after-hours": "After market close",
    "time-not-supplied": "Time not announced",
}


def log(msg):
    print(msg, file=sys.stderr)


def read_watchlist(path):
    symbols = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            symbols.append(line.split()[0].upper())
    return symbols


def fetch_day(day):
    """Return the list of earnings rows for one date (may be empty)."""
    url = API_URL.format(day=day.isoformat())
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    last_err = None
    for _attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            data = payload.get("data") or {}
            return data.get("rows") or []
        except Exception as exc:  # retry once, then let caller record it
            last_err = exc
            time.sleep(1.0)
    raise RuntimeError("fetch failed for {}: {}".format(day, last_err))


def collect_events(symbols, today):
    """Return (events, failed_days). Events are dicts sorted by date."""
    wanted = set(symbols)
    events = []
    failed_days = []
    for offset in range(WINDOW_DAYS + 1):
        day = today + timedelta(days=offset)
        try:
            rows = fetch_day(day)
        except Exception as exc:
            log(str(exc))
            failed_days.append(day)
            rows = []
        for row in rows:
            symbol = (row.get("symbol") or "").strip().upper()
            if symbol not in wanted:
                continue
            events.append(
                {
                    "date": day,
                    "symbol": symbol,
                    "name": (row.get("name") or "").strip(),
                    "time": TIME_LABELS.get(
                        (row.get("time") or "").strip(), "Time not announced"
                    ),
                    "fiscal_quarter": (row.get("fiscalQuarterEnding") or "").strip(),
                }
            )
        time.sleep(FETCH_SLEEP_SECONDS)
    events.sort(key=lambda e: (e["date"], e["symbol"]))
    return events, failed_days


def week_monday(day):
    return day - timedelta(days=day.weekday())


def md_escape(text):
    return text.replace("|", "\\|")


def render_calendar_md(symbols, events, failed_days, today):
    end = today + timedelta(days=WINDOW_DAYS)
    lines = []
    lines.append("# Earnings calendar — next {} days".format(WINDOW_DAYS))
    lines.append("")
    lines.append(
        "Generated: {} · Window: {} → {} · Watchlist: {}".format(
            datetime.now(NY).strftime("%Y-%m-%d %H:%M ET"),
            today.isoformat(),
            end.isoformat(),
            ", ".join(symbols) if symbols else "(empty)",
        )
    )
    lines.append("")
    lines.append(
        "Data source: Nasdaq earnings calendar (unofficial public endpoint). "
        "Dates are tentative — companies reschedule; always confirm on the "
        "company's investor-relations page."
    )
    lines.append("")
    if not symbols:
        lines.append("The watchlist is empty. Add one ticker per line to watchlist.txt.")
        lines.append("")
        return "\n".join(lines)
    if events:
        current_week = None
        for event in events:
            monday = week_monday(event["date"])
            if monday != current_week:
                current_week = monday
                if lines and lines[-1] != "":
                    lines.append("")
                lines.append("## Week of {}".format(monday.isoformat()))
                lines.append("")
                lines.append("| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |")
                lines.append("|---|---|---|---|---|")
            lines.append(
                "| {} | {} | {} | {} | {} |".format(
                    event["date"].isoformat(),
                    event["symbol"],
                    md_escape(event["name"]) or "—",
                    event["time"],
                    event["fiscal_quarter"] or "—",
                )
            )
        lines.append("")
    else:
        lines.append(
            "No earnings dates found for this watchlist in the next {} days.".format(
                WINDOW_DAYS
            )
        )
        lines.append("")
    found = {e["symbol"] for e in events}
    missing = [s for s in symbols if s not in found]
    if missing:
        lines.append("## No earnings date found in this window")
        lines.append("")
        for symbol in missing:
            lines.append(
                "- {} — no earnings date found in the next {} days "
                "(the company may report outside this window or may not "
                "have announced a date yet; ETFs do not report "
                "earnings).".format(symbol, WINDOW_DAYS)
            )
        lines.append("")
    if failed_days:
        lines.append(
            "Note: the data source did not respond for {} day(s): {}. "
            "Those dates may be incomplete in this calendar.".format(
                len(failed_days), ", ".join(d.isoformat() for d in failed_days)
            )
        )
        lines.append("")
    return "\n".join(lines)


def ics_escape(text):
    return (
        text.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def fold_line(line):
    """Fold a content line at 75 octets per RFC 5545."""
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return [line]
    parts = []
    chunk = b""
    for ch in line:
        encoded = ch.encode("utf-8")
        limit = 75 if not parts else 74
        if len(chunk) + len(encoded) > limit:
            parts.append(chunk.decode("utf-8"))
            chunk = encoded
        else:
            chunk += encoded
    if chunk:
        parts.append(chunk.decode("utf-8"))
    return [parts[0]] + [" " + p for p in parts[1:]]


def render_ics(events):
    dtstamp = datetime.now(ZoneInfo("UTC")).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Ezra-Zhao//earnings-calendar//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:Earnings calendar",
    ]
    for event in events:
        day = event["date"].strftime("%Y%m%d")
        summary = "{} earnings".format(event["symbol"])
        if event["name"]:
            summary += " — {}".format(event["name"])
        summary += " ({})".format(event["time"].lower())
        lines.append("BEGIN:VEVENT")
        lines.append("UID:{}-{}@ezra-zhao-earnings-calendar".format(day, event["symbol"]))
        lines.append("DTSTAMP:{}".format(dtstamp))
        lines.append("DTSTART;VALUE=DATE:{}".format(day))
        lines.append("SUMMARY:{}".format(ics_escape(summary)))
        lines.append(
            "DESCRIPTION:{}".format(
                ics_escape(
                    "Earnings date for {} ({}), {}. Tentative — confirm on the "
                    "company's investor-relations page. Source: Nasdaq earnings "
                    "calendar.".format(
                        event["symbol"], event["name"] or event["symbol"], event["time"]
                    )
                )
            )
        )
        lines.append("BEGIN:VALARM")
        lines.append("ACTION:DISPLAY")
        lines.append("TRIGGER:-P{}D".format(REMINDER_WITHIN_DAYS))
        lines.append(
            "DESCRIPTION:{}".format(ics_escape("{} earnings in {} days".format(
                event["symbol"], REMINDER_WITHIN_DAYS)))
        )
        lines.append("END:VALARM")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    folded = []
    for line in lines:
        folded.extend(fold_line(line))
    return "\r\n".join(folded) + "\r\n"


def render_reminder(events, today):
    upcoming = [
        e for e in events if 0 <= (e["date"] - today).days <= REMINDER_WITHIN_DAYS
    ]
    if not upcoming:
        return None
    lines = []
    lines.append("## Earnings within {} days".format(REMINDER_WITHIN_DAYS))
    lines.append("")
    for event in upcoming:
        lines.append(
            "- **{}** ({}) — {} · {}".format(
                event["symbol"],
                event["name"] or event["symbol"],
                event["date"].isoformat(),
                event["time"],
            )
        )
    lines.append("")
    lines.append(
        "Dates are tentative — confirm on the company's investor-relations "
        "page. Facts only. Not investment advice."
    )
    lines.append("")
    return "\n".join(lines)


def main():
    symbols = read_watchlist(WATCHLIST)
    today = datetime.now(NY).date()
    if symbols:
        events, failed_days = collect_events(symbols, today)
    else:
        events, failed_days = [], []

    with open(CALENDAR_MD, "w", encoding="utf-8") as f:
        f.write(render_calendar_md(symbols, events, failed_days, today))
    with open(EARNINGS_ICS, "w", encoding="utf-8", newline="") as f:
        f.write(render_ics(events))

    reminder = render_reminder(events, today)
    if reminder:
        with open(REMINDER_MD, "w", encoding="utf-8") as f:
            f.write(reminder)
    elif os.path.exists(REMINDER_MD):
        os.remove(REMINDER_MD)

    print(
        "Wrote calendar.md and earnings.ics: {} event(s) for {} symbol(s), "
        "{} failed day(s).".format(len(events), len(symbols), len(failed_days))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
