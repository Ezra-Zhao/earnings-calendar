# earnings-calendar · 自选股财报日历

**Fork 一下、改一个清单文件，每周自动生成一份未来 30 天的自选股财报日历——Markdown 表格 + 可导入的 .ics 文件，免 API key、免服务器。**

> ⚠️ **不是投资建议 / Not investment advice**
> 本工具只把公开的财报日期整理成日历：不含评级、不含预测、不含买卖建议。财报日期是暂定的，公司会改期，请以公司投资者关系（IR）页面的公告为准。
> Facts only — no ratings, no forecasts, no buy/sell suggestions. Earnings dates are tentative; always confirm on the company's investor-relations page.

[English](README.en.md) · [Español](README.es.md) · [Português](README.pt.md)

## 生成的日历长什么样

`calendar.md` 按周分组，例如 2026-11-27 的一次真实运行（验证用清单 CRM / AVGO / NKE，日期由数据源实时返回）：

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

`earnings.ics` 里每个财报日是一个全天事件，并自带提前 3 天的提醒（VALARM），导入手机或电脑的日历 App 即可：

```
BEGIN:VEVENT
UID:20261209-AVGO@ezra-zhao-earnings-calendar
DTSTART;VALUE=DATE:20261209
SUMMARY:AVGO earnings — Broadcom Inc. (after market close)
BEGIN:VALARM
ACTION:DISPLAY
TRIGGER:-P3D
END:VALARM
END:VEVENT
```

窗口内没有财报的清单代码会被如实列在日历末尾的「No earnings date found in this window」一节。仓库自带的示例清单（AAPL / MSFT / SPY）下一次财报在 2027 年 1 月下旬，落在 30 天窗口之外。因此当前生成的日历如实显示为「窗口内无日期」——换上你自己的清单即可。

## 5 分钟上手

1. **Fork 本仓库**到你自己的 GitHub 账号。
2. **编辑 `watchlist.txt`**：每行一个美股代码，删掉不要的、加上你自己的。
3. **启用工作流**：到你 fork 的仓库 **Actions** 页，启用 “Earnings calendar”（GitHub 对 fork 仓库的定时工作流默认禁用，需要手动点一次启用）。
4. 完成。此后每周一 13:00 UTC 自动刷新 `calendar.md` 与 `earnings.ics` 并提交回仓库；也可以在 Actions 页手动触发（workflow_dispatch）。
5. **订阅日历**：把 fork 后仓库里 `earnings.ics` 的 raw 链接加到你的日历 App 的「订阅日历」里，或下载后导入——每周自动更新。

想先在本地试跑：

```bash
python3 earnings.py   # 只用 Python 标准库，无需 pip install
cat calendar.md
```

## 可选：3 天内财报 Issue 提醒

默认关闭。开启后，若清单里有公司在 3 天内发财报，工作流会开一个 Issue 提醒。开启方法：仓库 **Settings → Secrets and variables → Actions → Variables** 新增变量 `CREATE_REMINDER_ISSUE` = `true`。

## 口径与边界

- **窗口**：从运行当天起的 30 天（含当天，共 31 天），按数据源逐日查询。
- **Time (ET) 列**：`Before market open` = 盘前发布，`After market close` = 盘后发布，`Time not announced` = 数据源未给出时间。
- **查不到日期**不等于公司不发财报：可能尚未宣布日期、可能落在窗口之外；ETF（如 SPY）本身不发财报。清单里的坏代码会被如实列入「未查到」一节，不会中断生成。
- **数据源故障**：若某几天数据源无响应，日历末尾会注明是哪几天，该几日数据可能不全。
- **日期暂定**：公司经常改期或临近才确认，重要日期请以公司 IR 页面为准。

## 数据来源

Nasdaq 财报日历的公开接口（`api.nasdaq.com/api/calendar/earnings`，非官方接口、免 key）。本工具以礼貌节奏逐日查询（每次运行 31 次请求、间隔 0.35 秒）。接口若将来失效，日历会如实标注失败日期，不会编造日期。

交叉核对示例：本页样例中 AVGO 的 2026-12-09（盘后）与 MarketBeat 的 Broadcom 财报页一致（两边都标注为预计日期）。

## 姊妹项目

- [stock-review-lite](https://github.com/Ezra-Zhao/stock-review-lite)：每个交易日收盘后生成自选股复盘日报（纯事实表格）。
- [watchlist-alerts](https://github.com/Ezra-Zhao/watchlist-alerts)：自选股异动达到你设的阈值时，开 Issue 提醒。

## 文件结构

```
earnings.py                    # 全部逻辑（标准库实现）
watchlist.txt                  # 自选清单，一行一个代码
calendar.md                    # 生成的财报日历（自动提交）
earnings.ics                   # 生成的 iCalendar 文件（自动提交）
.github/workflows/earnings.yml
```

## License

MIT © 2026 Guangyi Zhao
