#!/usr/bin/env python3
"""把法令異動發成 Teams 卡片（透過 Teams Workflows 的 webhook）。

讀 data/alerts.json，對還沒通知過的異動（或 stage 有變的）發一張 Adaptive Card，
依 config/notify.json 的分類決定 owner、副本與頻道，並算出調整截止日
（每月最後一週計薪，截止日為計薪週前一個工作日）。已發送的記在 data/notified.json。

環境變數：
  TEAMS_WEBHOOK_URL  預設頻道的 webhook 網址（必要，除非 --dry-run）
  TEAMS_WEBHOOKS     選用，JSON：{"頻道鍵": "webhook 網址", ...}，對應 config 的 channel

用法：
  python3 tools/notify_teams.py              發送新的異動
  python3 tools/notify_teams.py --dry-run    只印出卡片，不發送、不記錄
  python3 tools/notify_teams.py --test       發一張測試卡片到預設頻道
  python3 tools/notify_teams.py --force      不論有無新異動，都推播一次（強制推播）

config/notify.json：
  only_categories.categories  有填就只發這些分類（其他分類略過、不記錄，移除後會補發）
  force_send.dates            這些日期（台北時間）的排程會強制推播一次
"""
import argparse
import calendar
import datetime as dt
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TZ = dt.timezone(dt.timedelta(hours=8))  # 台北時間
SITE = "https://auocorphr.github.io/compliance-calendar/"


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


def save(path, obj):
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def prev_workday(d):
    d -= dt.timedelta(days=1)
    while d.weekday() >= 5:  # 週六、週日
        d -= dt.timedelta(days=1)
    return d


def month_deadline(year, month, calc_days):
    """該月計薪週（最後 calc_days 天）前一個工作日。國定假日未扣除。"""
    last = calendar.monthrange(year, month)[1]
    calc_start = dt.date(year, month, last - calc_days + 1)
    return prev_workday(calc_start), calc_start


def adjust_deadline(alert, today, payroll):
    """生效月的計薪截止日；若已過（例如追溯生效），改用今天之後最近的一次。"""
    if alert.get("deadline"):
        return dt.date.fromisoformat(alert["deadline"]), None
    calc_days = payroll.get("calc_week_days", 7)
    eff = dt.date.fromisoformat(alert["effective"]) if alert.get("effective") else today
    y, m = eff.year, eff.month
    if (y, m) < (today.year, today.month):
        y, m = today.year, today.month
    while True:
        dl, calc = month_deadline(y, m, calc_days)
        if dl >= today:
            return dl, calc
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def fmt(d):
    return f"{d.year}/{d.month}/{d.day}（{'一二三四五六日'[d.weekday()]}）"


NAME_SPLIT = re.compile(r"\s*[、,，;；]\s*")
MAIL_SPLIT = re.compile(r"[、,，;；\s]+")


def people(names, emails):
    """把名字和信箱配對成 (顯示文字, 標註實體清單)。沒有信箱就只顯示名字。"""
    names = [n for n in NAME_SPLIT.split(names or "") if n]
    emails = [e for e in MAIL_SPLIT.split(emails or "") if e]
    if not emails:
        return "、".join(names), []
    role = ""
    if len(names) != len(emails):
        role = "、".join(names)  # 例如一個窗口名稱對多個信箱：保留窗口名稱，後面逐一 @
        names = [e.split("@")[0] for e in emails]
    shown, ents = [], []
    for n, e in zip(names, emails):
        shown.append(f"<at>{n}</at>")
        ents.append({"type": "mention", "text": f"<at>{n}</at>",
                     "mentioned": {"id": e, "name": n}})
    text = "、".join(shown)
    return (f"{role}（{text}）" if role else text), ents


def build_card(alert, cat, deadline, calc, today, kicker="法令異動通知"):
    owner_text, owner_ents = people(cat.get("owner", "未指定"),
                                    cat.get("owner_email", cat.get("mention", "")))
    cc_text, cc_ents = people(cat.get("cc", ""), cat.get("cc_email", ""))
    days = (deadline - today).days
    facts = [
        {"title": "分類", "value": alert.get("category", "未分類")},
        {"title": "階段", "value": alert.get("stage", "")},
        {"title": "影響範圍", "value": alert.get("scope", "")},
        {"title": "主管機關", "value": alert.get("agency", "")},
        {"title": "公告日", "value": alert.get("published", "")},
        {"title": "生效日", "value": alert.get("effective", "")},
    ]
    facts = [f for f in facts if f["value"]]
    due = f"調整截止：{fmt(deadline)}，還有 {days} 天"
    if calc:
        due += f"（{calc.month} 月計薪週 {calc.month}/{calc.day} 開始）"
    card = {
        "type": "AdaptiveCard",
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "version": "1.4",
        "msteams": {"width": "Full"},
        "body": [
            {"type": "TextBlock", "text": kicker, "size": "Small",
             "weight": "Bolder", "color": "Accent"},
            {"type": "TextBlock", "text": alert["title"], "size": "Large",
             "weight": "Bolder", "wrap": True},
            {"type": "TextBlock", "text": due, "color": "Attention" if days <= 7 else "Warning",
             "weight": "Bolder", "wrap": True},
            {"type": "TextBlock", "text": f"**owner**：{owner_text}", "wrap": True},
            {"type": "TextBlock", "text": f"**副本**：{cc_text or '無'}", "wrap": True,
             "spacing": "None"},
            {"type": "FactSet", "facts": facts},
            {"type": "TextBlock", "text": alert.get("summary", ""), "wrap": True},
        ],
        "actions": [
            {"type": "Action.OpenUrl", "title": "官方公告", "url": alert["source"]},
            {"type": "Action.OpenUrl", "title": "法遵行事曆", "url": SITE},
        ],
    }
    ents, seen = [], set()
    for e in owner_ents + cc_ents:
        if e["text"] not in seen:
            seen.add(e["text"])
            ents.append(e)
    if ents:
        card["msteams"]["entities"] = ents
    return card


def envelope(card):
    return {"type": "message", "attachments": [{
        "contentType": "application/vnd.microsoft.card.adaptive",
        "contentUrl": None, "content": card}]}


def post(url, card):
    req = urllib.request.Request(
        url, data=json.dumps(envelope(card), ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        if r.status >= 300:
            raise RuntimeError(f"Teams 回應 {r.status}")


def webhook_for(cat, hooks, default):
    key = cat.get("channel", "").strip()
    if key:
        if key in hooks:
            return hooks[key]
        print(f"警告：TEAMS_WEBHOOKS 沒有「{key}」，改發到預設頻道", file=sys.stderr)
    return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--today", help="指定今天日期 YYYY-MM-DD（測試用）")
    ap.add_argument("--remind", action="store_true", help="不論星期幾，都發施行前提醒")
    ap.add_argument("--force", action="store_true", help="不論有無新異動，都強制推播一次")
    a = ap.parse_args()

    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(TZ).date()
    cfg = load("config/notify.json")
    cats, payroll = cfg["categories"], cfg.get("payroll", {})
    default = os.environ.get("TEAMS_WEBHOOK_URL", "").strip()
    hooks = json.loads(os.environ.get("TEAMS_WEBHOOKS", "").strip() or "{}")
    if not default and not a.dry_run:
        sys.exit("沒有設定 TEAMS_WEBHOOK_URL。請在 GitHub repo 的 Settings → Secrets and variables → Actions 新增。")

    if a.test:
        dl, calc = adjust_deadline({}, today, payroll)
        card = build_card({
            "title": "測試通知：Teams 連線成功",
            "category": "測試", "stage": "測試",
            "summary": "這是一張測試卡片。看得到這張，代表 GitHub 每日檢查已經能發通知到這個頻道。",
            "source": SITE}, {"owner": "（測試）"}, dl, calc, today)
        if a.dry_run:
            print(json.dumps(envelope(card), ensure_ascii=False, indent=2))
        else:
            post(default, card)
            print("已發送測試卡片")
        return

    alerts = load("data/alerts.json")["alerts"]
    only = [c for c in cfg.get("only_categories", {}).get("categories", []) if c]
    if only:
        skipped = [al for al in alerts if al.get("category") not in only]
        alerts = [al for al in alerts if al.get("category") in only]
        print(f"只發 {'、'.join(only)}，略過其他分類 {len(skipped)} 則")
    state = load("data/notified.json")
    sent = state.setdefault("sent", {})
    count = 0
    for al in alerts:
        key = f"{al['id']}|{al.get('stage', '')}"
        if key in sent:
            continue
        cat = cats.get(al.get("category"), {"owner": "未指定（請在 config/notify.json 補上分類）"})
        dl, calc = adjust_deadline(al, today, payroll)
        card = build_card(al, cat, dl, calc, today)
        if a.dry_run:
            print(json.dumps(envelope(card), ensure_ascii=False, indent=2))
            continue
        post(webhook_for(cat, hooks, default), card)
        sent[key] = {"at": dt.datetime.now(TZ).isoformat(timespec="seconds"),
                     "deadline": dl.isoformat()}
        count += 1
        print(f"已通知：{al['title']}（{al.get('stage', '')}）→ {cat.get('owner')}")

    # 施行前提醒：施行日前 days_before 天內，每週固定一天（預設週一）提醒一次
    rcfg = cfg.get("reminder", {})
    weekday, before = rcfg.get("weekday", 0), rcfg.get("days_before", 30)
    if a.remind or today.weekday() == weekday:
        for al in alerts:
            if not al.get("effective"):
                continue
            eff = dt.date.fromisoformat(al["effective"])
            left = (eff - today).days
            if not 0 < left <= before:
                continue
            key = f"remind|{al['id']}|{today.isoformat()}"
            if key in sent:
                continue
            cat = cats.get(al.get("category"), {"owner": "未指定（請在 config/notify.json 補上分類）"})
            dl, calc = adjust_deadline(al, today, payroll)
            card = build_card(al, cat, dl, calc, today,
                              kicker=f"施行前提醒：{fmt(eff)} 施行，還有 {left} 天")
            if a.dry_run:
                print(json.dumps(envelope(card), ensure_ascii=False, indent=2))
                continue
            post(webhook_for(cat, hooks, default), card)
            sent[key] = {"at": dt.datetime.now(TZ).isoformat(timespec="seconds")}
            count += 1
            print(f"施行前提醒：{al['title']}（還有 {left} 天）→ {cat.get('owner')}")

    # 強制推播：指定日期（或 --force）不論有無新異動都發一次，同一天只發一次
    force_dates = cfg.get("force_send", {}).get("dates", [])
    if a.force or today.isoformat() in force_dates:
        fkey = f"force|{today.isoformat()}"
        if a.force or fkey not in sent:
            note = "本次有新的法規更新（見上方卡片）" if count else "本次沒有新的法規更新"
            kicker = f"強制推播｜{note}，以下為目前追蹤中的法令"
            scope = "、".join(only) if only else "全部分類"
            if not alerts:
                cards = [(build_card({
                    "title": f"目前沒有追蹤中的法令（{scope}）",
                    "category": scope, "stage": "強制推播",
                    "summary": "這是排定的強制推播。看得到這張，代表排程通知運作正常。",
                    "source": SITE}, {"owner": "（強制推播）"},
                    *adjust_deadline({}, today, payroll), today, kicker=f"強制推播｜{note}"),
                    default)]
            else:
                cards = []
                for al in alerts:
                    cat = cats.get(al.get("category"), {"owner": "未指定"})
                    dl, calc = adjust_deadline(al, today, payroll)
                    cards.append((build_card(al, cat, dl, calc, today, kicker=kicker),
                                  webhook_for(cat, hooks, default)))
            for card, url in cards:
                if a.dry_run:
                    print(json.dumps(envelope(card), ensure_ascii=False, indent=2))
                    continue
                post(url, card)
                count += 1
            if not a.dry_run:
                sent[fkey] = {"at": dt.datetime.now(TZ).isoformat(timespec="seconds"),
                              "cards": len(cards)}
                print(f"強制推播：發送 {len(cards)} 張（{scope}）")

    if not a.dry_run:
        save("data/notified.json", state)
    print(f"共發送 {count} 則")


if __name__ == "__main__":
    main()
