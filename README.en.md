# earnings-calendar

**Fork it, edit one list file, and every week a calendar of your watchlist's earnings dates for the next 30 days is generated automatically — a Markdown table plus an importable .ics file. No API key, no server.**

> ⚠️ **Not investment advice**
> This tool only turns publicly announced earnings dates into a calendar: no ratings, no forecasts, no buy/sell suggestions. Earnings dates are tentative — companies reschedule; always confirm on the company's investor-relations page.
> Facts only.

[中文](README.md) · [Español](README.es.md) · [Português](README.pt.md)

## What the calendar looks like

`calendar.md` is grouped by week. From a real run on 2026-11-27 (verification watchlist CRM / AVGO / NKE, dates returned live by the data source):

```markdown
## Week of 2026-11-30

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-02 | CRM | Salesforce, Inc. | After market close | Oct/2026 |

## Week of 2026-12-07

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-09 | AVGO | Broadcom Inc. | After market close | Oct/2026 |

## Week of 2026-12-14

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-17 | NKE | Nike, Inc. | After market close | Nov/2026 |
```

In `earnings.ics`, each earnings date is an all-day event with a built-in reminder 3 days before (VALARM) — import it into your calendar app and you are done.

Symbols with no earnings date in the window are listed honestly at the end of the calendar ("No earnings date found in this window"). The shipped example watchlist (AAPL / MSFT / SPY) reports next in late January 2027, outside the 30-day window, so its generated calendar currently shows that empty state — put in your own list and it fills up.

## Setup (5 minutes)

1. **Fork this repository.**
2. **Edit `watchlist.txt`**: one US ticker per line.
3. **Enable the workflow**: in your fork, open the **Actions** tab and enable "Earnings calendar" (GitHub disables scheduled workflows on forks by default).
4. Done. It refreshes `calendar.md` and `earnings.ics` every Monday at 13:00 UTC and commits them back; you can also run it manually (workflow_dispatch).
5. **Subscribe**: add the raw link of `earnings.ics` in your fork to your calendar app's "subscribe to calendar", or download and import the file.

Local dry run:

```bash
python3 earnings.py   # Python standard library only, no pip install
cat calendar.md
```

## Optional: an Issue when earnings are within 3 days

Off by default. To enable, add the repository variable `CREATE_REMINDER_ISSUE` = `true` (Settings → Secrets and variables → Actions → Variables). The workflow then opens one Issue whenever a watchlist company reports within 3 days.

## Definitions and limits

- **Window**: the 30 days starting today (31 days including today), queried day by day.
- **Time (ET)**: `Before market open`, `After market close`, or `Time not announced` when the source gives no time.
- **Not found ≠ not reporting**: a company may not have announced a date yet, or may report outside the window; ETFs (e.g. SPY) do not report earnings. A bad ticker is listed in the "not found" section and never stops the run.
- **Source outages**: if the data source fails for some days, the calendar notes exactly which days, and those days may be incomplete.
- **Tentative dates**: companies reschedule or confirm late — for anything important, check the company's IR page.

## Data source

The Nasdaq earnings calendar public endpoint (`api.nasdaq.com/api/calendar/earnings`, unofficial, no key). The tool queries politely — 31 requests per run, 0.35 s apart. If the endpoint ever goes away, the calendar will say which days failed instead of inventing dates.

Cross-check example: the AVGO date above (2026-12-09, after market close) matches MarketBeat's Broadcom earnings page; both mark it as estimated.

## Sibling projects

- [stock-review-lite](https://github.com/Ezra-Zhao/stock-review-lite): a factual daily review table for your watchlist after every close.
- [watchlist-alerts](https://github.com/Ezra-Zhao/watchlist-alerts): opens an Issue when a watchlist symbol crosses thresholds you set.

## License

MIT © 2026 Guangyi Zhao
