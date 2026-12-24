#!/usr/bin/env python3
"""把法令異動發成 Teams 卡片（透過 Teams Workflows 的 webhook）。

讀 data/alerts.json，對還沒通知過的異動（或 stage 有變的）發一張 Adaptive Card，
依 config/notify.json 的分類決定 owner、副本與頻道，並算出調整截止日
（每月最後一週計薪，截止日為計薪週前一個工作日）。已發送的記在 data/notified.json。

一則異動可以屬於多個分類（categories 清單；沒有就用 category）。每個分類各發到自己的
頻道，兩個分類用同一個 webhook 時只發一張。沒設 webhook 的分類先略過、不記錄，設好後補發。

環境變數：每個分類一個 webhook 網址，名稱寫在 config 各分類的 secret
（例如 TEAMS_WEBHOOK_WAGE）；沒設時改用 fallback_secret（目前只有兵役與替代役有）。
要 @ 的信箱也從環境變數讀（config 的 emails_secret，例如 TEAMS_EMAILS_WAGE），格式：
  owner: a@example.com; b@example.com
  副本: c@example.com
執行紀錄是公開的，任何訊息都不要印出信箱或網址。

用法：
  python3 tools/notify_teams.py              發送新的異動
  python3 tools/notify_teams.py --dry-run    只印出卡片，不發送、不記錄
  python3 tools/notify_teams.py --test       發測試卡片到每個已設定 webhook 的頻道
  python3 tools/notify_teams.py --test --category 社會保險   只測一個分類
  python3 tools/notify_teams.py --test --mention             測試卡片實際 @ owner 與副本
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
import urllib.error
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
EMAIL = re.compile(r"[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+")
EMAIL_LINE = re.compile(r"(owner|副本|cc)\s*[:：](.*)", re.I)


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


def people_of(cats, role, default=""):
    """合併多個分類的 owner（或 cc），重複的只列一次。"""
    texts, ents = [], []
    for c in cats:
        text, found = people(c.get(role) or default, c.get(f"{role}_email", ""))
        if text and text not in texts:
            texts.append(text)
            ents += found
    return "、".join(texts), ents


def categories_of(alert):
    """這則異動的所有分類；第一個是主分類。"""
    names = alert.get("categories") or [alert.get("category") or "未分類"]
    return list(dict.fromkeys(names))


def build_card(alert, cats, deadline, calc, today, kicker="法令異動通知"):
    owner_text, owner_ents = people_of(cats, "owner", "未指定")
    cc_text, cc_ents = people_of(cats, "cc")
    days = (deadline - today).days
    facts = [
        {"title": "分類", "value": "、".join(categories_of(alert))},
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


def try_post(url, card, label):
    """發送一張卡片，回傳是否成功。一個頻道失敗不影響其他頻道，也不印出網址。"""
    try:
        post(url, card)
        return True
    except urllib.error.HTTPError as e:
        reason = f"Teams 回應 {e.code}"
    except (OSError, RuntimeError) as e:
        reason = type(e).__name__
    print(f"::error::發送失敗（{label}）：{reason}，請檢查該分類的 webhook")
    return False


def parse_emails(text):
    """解析信箱 secret，回傳 {"owner_email": ..., "cc_email": ...}；格式不對時丟 ValueError。"""
    out = {}
    for line in filter(None, (x.strip() for x in text.splitlines())):
        m = EMAIL_LINE.fullmatch(line)
        if not m:
            raise ValueError("每行要以「owner:」或「副本:」開頭")
        # 也接受 Outlook 收件人的「名字 <信箱>」
        parts = [p.strip() for p in re.split(r"[;；,，、]+", m.group(2)) if p.strip()]
        found = [re.sub(r".*<([^<>]+)>", r"\1", p).strip() for p in parts]
        if not all(EMAIL.fullmatch(e) for e in found):
            raise ValueError("有信箱格式不對")
        out["owner_email" if m.group(1).lower() == "owner" else "cc_email"] = "; ".join(found)
    return out


def with_emails(cats):
    """把 secret 裡的信箱合進各分類設定。沒設或格式不對時，卡片只寫名字、不 @。"""
    out = {}
    for name, c in cats.items():
        var = c.get("emails_secret", "")
        try:
            found = parse_emails(os.environ.get(var, ""))
        except ValueError as e:
            print(f"::error::{var} 格式不對（{e}），「{name}」的卡片先不 @ 標註")
            found = {}
        out[name] = {**c, **found}
    return out


def load_hooks(cats):
    """分類 → webhook 網址，只含有設定的分類。"""
    hooks = {}
    for name, c in cats.items():
        for var in (c.get("secret"), c.get("fallback_secret")):
            url = os.environ.get(var, "").strip() if var else ""
            if not url:
                continue
            if url.startswith("https://"):
                hooks[name] = url
            else:
                print(f"::error::{var} 不是 https:// 開頭的網址，「{name}」先不發送")
            break
    return hooks


def group_by_channel(names, hooks):
    """把分類依 webhook 分組，同一頻道只出現一次：[(網址, [分類, ...]), ...]"""
    groups = {}
    for n in names:
        if n in hooks:
            groups.setdefault(hooks[n], []).append(n)
    return list(groups.items())


def write_summary(cats, hooks):
    """在 Actions 執行結果頁列出各分類有沒有設定 webhook 與信箱（不含內容）。"""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not path:
        return
    rows = ["| 分類 | Webhook secret | 狀態 | 信箱 secret | 狀態 |", "|---|---|---|---|---|"]
    for name, c in cats.items():
        own = os.environ.get(c.get("secret", ""), "").strip()
        status = "未設定" if name not in hooks else "已設定" if own else f"沿用 {c['fallback_secret']}"
        mails = "已設定" if c.get("owner_email") or c.get("cc_email") else "未設定（不 @）"
        rows.append(f"| {name} | `{c.get('secret', '')}` | {status} "
                    f"| `{c.get('emails_secret', '')}` | {mails} |")
    with open(path, "a", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")


class Sender:
    def __init__(self, cats, hooks, allowed, sent, today, payroll, dry_run):
        self.cats, self.hooks, self.allowed = cats, hooks, allowed
        self.sent, self.today, self.payroll = sent, today, payroll
        self.dry_run = dry_run
        self.count = self.failed = 0

    def deliver(self, url, card, label):
        if self.dry_run:
            print(f"--- 發到：{label}")
            print(json.dumps(envelope(card), ensure_ascii=False, indent=2))
            return True
        ok = try_post(url, card, label)
        self.count += ok
        self.failed += not ok
        return ok

    def send(self, alert, kicker, key=None):
        """發到這則異動各分類的頻道。有 key 就記錄已發的分類，之後不重複發。"""
        names = [n for n in categories_of(alert) if n in self.allowed]
        record = self.sent.get(key) if key else None
        if record is not None:
            if "categories" not in record:  # 分頻道之前的紀錄，視為全部發過
                return
            done = record["categories"]
            used = {self.hooks.get(n) for n in done}
            names = [n for n in names if n not in done and self.hooks.get(n) not in used]
        missing = [n for n in names if n not in self.hooks]
        if missing:
            print(f"略過（未設定 webhook）：{alert['title']} → {'、'.join(missing)}")
        dl, calc = adjust_deadline(alert, self.today, self.payroll)
        for url, group in group_by_channel(names, self.hooks):
            label = "、".join(group)
            card = build_card(alert, [self.cats[n] for n in group], dl, calc, self.today, kicker)
            if not self.deliver(url, card, label) or self.dry_run:
                continue
            print(f"已發送：{alert['title']}（{alert.get('stage', '')}）→ {label}")
            if key:
                rec = self.sent.setdefault(key, {"categories": []})
                rec["at"] = dt.datetime.now(TZ).isoformat(timespec="seconds")
                rec["deadline"] = dl.isoformat()
                rec["categories"] += group


def send_tests(cats, hooks, today, payroll, only, mention, dry_run):
    names = [only] if only else list(cats)
    if only and only not in hooks:
        sys.exit(f"「{only}」還沒有設定 webhook，請新增 secret {cats[only].get('secret')}")
    dl, calc = adjust_deadline({}, today, payroll)
    failed = 0
    for url, group in group_by_channel(names, hooks):
        label = "、".join(group)
        card = build_card({
            "title": "測試通知：Teams 連線成功",
            "categories": group, "stage": "測試",
            "summary": f"這是一張測試卡片。看得到這張，代表「{label}」的法令通知會發到這個頻道。",
            "source": SITE}, [cats[n] for n in group] if mention else [{"owner": "（測試）"}],
            dl, calc, today)
        if dry_run:
            print(f"--- 發到：{label}")
            print(json.dumps(envelope(card), ensure_ascii=False, indent=2))
        elif try_post(url, card, label):
            print(f"已發送測試卡片 → {label}")
        else:
            failed += 1
    if failed:
        sys.exit(f"{failed} 個頻道發送失敗")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--category", help="搭配 --test，只測這個分類")
    ap.add_argument("--mention", action="store_true", help="搭配 --test，實際 @ owner 與副本")
    ap.add_argument("--today", help="指定今天日期 YYYY-MM-DD（測試用）")
    ap.add_argument("--remind", action="store_true", help="不論星期幾，都發施行前提醒")
    ap.add_argument("--force", action="store_true", help="不論有無新異動，都強制推播一次")
    a = ap.parse_args()

    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(TZ).date()
    cfg = load("config/notify.json")
    cats, payroll = with_emails(cfg["categories"]), cfg.get("payroll", {})
    if a.category and a.category not in cats:
        sys.exit(f"找不到分類「{a.category}」")
    if a.dry_run:  # 不需要真的 webhook；每個分類當成各自的頻道
        hooks = {n: f"dry-run:{n}" for n in cats}
    else:
        hooks = load_hooks(cats)
        write_summary(cats, hooks)
        if not hooks:
            print("::warning::還沒有設定任何分類的 webhook，略過通知。設定方式見 docs/teams-setup.md")
            return

    if a.test:
        send_tests(cats, hooks, today, payroll, a.category, a.mention, a.dry_run)
        return

    alerts = load("data/alerts.json")["alerts"]
    for name in dict.fromkeys(n for al in alerts for n in categories_of(al) if n not in cats):
        print(f"::warning::config/notify.json 沒有分類「{name}」，無法發送")
    only = [c for c in cfg.get("only_categories", {}).get("categories", []) if c]
    allowed = [n for n in cats if not only or n in only]
    if only:
        total = len(alerts)
        alerts = [al for al in alerts if set(categories_of(al)) & set(only)]
        print(f"只發 {'、'.join(only)}，略過其他分類 {total - len(alerts)} 則")
    state = load("data/notified.json")
    sent = state.setdefault("sent", {})
    sender = Sender(cats, hooks, allowed, sent, today, payroll, a.dry_run)

    for al in alerts:
        sender.send(al, "法令異動通知", f"{al['id']}|{al.get('stage', '')}")

    # 施行前提醒：施行日前 days_before 天內，每週固定一天（預設週一）提醒一次
    rcfg = cfg.get("reminder", {})
    weekday, before = rcfg.get("weekday", 0), rcfg.get("days_before", 30)
    if a.remind or today.weekday() == weekday:
        for al in alerts:
            if not al.get("effective"):
                continue
            eff = dt.date.fromisoformat(al["effective"])
            left = (eff - today).days
            if 0 < left <= before:
                sender.send(al, f"施行前提醒：{fmt(eff)} 施行，還有 {left} 天",
                            f"remind|{al['id']}|{today.isoformat()}")

    # 強制推播：指定日期（或 --force）不論有無新異動都發一次，同一天只發一次
    force_dates = cfg.get("force_send", {}).get("dates", [])
    fkey = f"force|{today.isoformat()}"
    if a.force or (today.isoformat() in force_dates and fkey not in sent):
        before_force = sender.count
        note = "本次有新的法規更新（見上方卡片）" if before_force else "本次沒有新的法規更新"
        for al in alerts:
            sender.send(al, f"強制推播｜{note}，以下為目前追蹤中的法令")
        if not alerts:
            dl, calc = adjust_deadline({}, today, payroll)
            for url, group in group_by_channel(allowed, hooks):
                label = "、".join(group)
                sender.deliver(url, build_card({
                    "title": f"目前沒有追蹤中的法令（{label}）",
                    "categories": group, "stage": "強制推播",
                    "summary": "這是排定的強制推播。看得到這張，代表排程通知運作正常。",
                    "source": SITE}, [{"owner": "（強制推播）"}], dl, calc, today,
                    kicker=f"強制推播｜{note}"), label)
        forced = sender.count - before_force
        if forced:
            sent[fkey] = {"at": dt.datetime.now(TZ).isoformat(timespec="seconds"), "cards": forced}
            print(f"強制推播：發送 {forced} 張")

    if not a.dry_run:
        save("data/notified.json", state)
    print(f"共發送 {sender.count} 則")
    if sender.failed:
        sys.exit(f"{sender.failed} 則發送失敗，下次執行會再試")


if __name__ == "__main__":
    main()
