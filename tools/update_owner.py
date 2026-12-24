#!/usr/bin/env python3
"""依「調整通知對象」表單的內容更新 config/notify.json。

用法：python3 tools/update_owner.py <issue body 檔案>
成功時印出變更摘要；表單內容有誤時以非 0 結束並印出原因。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "config", "notify.json")
FIELDS = {"法令分類": "category", "主要 owner": "owner", "副本": "cc"}
LABELS = {"owner": "owner", "cc": "副本"}


def parse(body):
    out = {}
    for m in re.finditer(r"^###\s*(.+?)\s*\n(.*?)(?=^###\s|\Z)", body, re.S | re.M):
        key = FIELDS.get(m.group(1).strip())
        val = m.group(2).strip()
        if key and val and val != "_No response_":
            out[key] = val
    return out


def main():
    body = open(sys.argv[1], encoding="utf-8").read()
    form = parse(body)
    cfg = json.load(open(CFG, encoding="utf-8"))
    cat = form.pop("category", None)
    if cat not in cfg["categories"]:
        sys.exit(f"找不到法令分類「{cat}」")
    if not form:
        sys.exit("沒有填任何要修改的欄位")
    entry = cfg["categories"][cat]
    changes = []
    for k, v in form.items():
        v = "" if v == "-" else v
        if "@" in v:  # config 與回覆都是公開的
            sys.exit(f"{LABELS[k]}請填名字或職稱，不要填信箱。信箱請放 GitHub secret，見 docs/teams-setup.md")
        if k == "owner" and not v:
            sys.exit("主要 owner 不能清空")
        old = entry.get(k, "")
        if old != v:
            entry[k] = v
            changes.append(f"- {LABELS.get(k, k)}：{old or '（空）'} → {v or '（空）'}")
    if not changes:
        print(f"「{cat}」沒有變更")
        return
    with open(CFG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"已更新「{cat}」：\n" + "\n".join(changes))


if __name__ == "__main__":
    main()
