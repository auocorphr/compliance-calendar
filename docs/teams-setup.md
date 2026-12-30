# Teams 通知設定

每天台北時間 08:00，GitHub Actions 會檢查 `data/alerts.json`，把還沒通知過的法令異動發成一張卡片到 Teams 頻道。卡片寫明法令、分類、owner、副本、生效日和**調整截止日**（計薪週前一個工作日），並附官方公告連結。同一則異動的階段（例如一讀 → 三讀）改變時會再發一次。`data/alerts.json` 一有新增，也會馬上發送。

**施行前提醒**：法令施行日前 30 天內，每週一早上會再推一張「施行前提醒」卡片，寫明還有幾天施行，即使沒有新異動也會發。天數與星期幾可在 `config/notify.json` 的 `reminder` 調整（`weekday` 0 = 週一）。

## 1. 在 Teams 建立 webhook（建議用電腦版或網頁版 Teams）
1. 建好收通知的頻道，例如「法令異動通知」。
2. 在頻道名稱旁點「⋯」→「Workflows」。
3. 選範本 **Send webhook alerts to a channel**（將 Webhook 警示傳送到頻道）。不要選「from specific people」或「from people in an org」，那兩個需要額外驗證，GitHub 無法使用。
4. 確認 Team 與頻道，按「儲存」，再按「複製」取得 webhook 網址。

webhook 網址等同鑰匙，請只存在 GitHub secret，不要貼到其他地方。

## 2. 把網址存進 GitHub（手機瀏覽器也可以）
1. 開 https://github.com/auocorphr/compliance-calendar/settings/secrets/actions
2. 按 **New repository secret**。
3. Name 填下表中該分類的名稱，Secret 貼上該頻道的 webhook 網址，按 **Add secret**。

### 各分類的 secret 名稱
| 法令分類 | Secret 名稱 |
|---|---|
| 工資與薪酬 | `TEAMS_WEBHOOK_WAGE` |
| 工時與假勤 | `TEAMS_WEBHOOK_LEAVE` |
| 社會保險 | `TEAMS_WEBHOOK_INSURANCE` |
| 退休與年金 | `TEAMS_WEBHOOK_INSURANCE`（和社會保險共用） |
| 稅務與扣繳 | `TEAMS_WEBHOOK_TAX` |
| 福利與獎酬 | `TEAMS_WEBHOOK_BENEFIT` |
| 職業安全衛生 | `TEAMS_WEBHOOK_SAFETY` |
| 招募與特定人員進用 | `TEAMS_WEBHOOK_HIRING` |
| 外國人與身心障礙者進用 | `TEAMS_WEBHOOK_REGULATED` |
| 兵役與替代役 | `TEAMS_WEBHOOK_RDSS` |
| 職場平權與申訴 | `TEAMS_WEBHOOK_EQUALITY` |

- 只要設定需要的分類。沒設定的分類先不發送、也不記錄，設好後會補發。
- 例外：兵役與替代役沒設定時，沿用原本的 `TEAMS_WEBHOOK_URL`。其他分類不會發到那個頻道。
- 社會保險和退休與年金共用一個 secret，發到同一個頻道。其他分類要共用頻道時，把同一個網址貼到各自的 secret 即可。
- 一則法令屬於多個分類時，會發到每個分類的頻道；頻道相同就只發一張。每張卡片只 @ 該頻道所屬分類的 owner 與副本。
- 要換頻道，按該 secret 右邊的鉛筆貼上新網址。GitHub 不會顯示已存的內容，只能覆蓋。

## 3. 發測試卡片
1. 開 https://github.com/auocorphr/compliance-calendar/actions/workflows/notify-teams.yml
2. 按 **Run workflow**，保持「只發測試卡片」打勾，選要測試的分類（或「全部已設定的分類」），再按綠色 **Run workflow**。
3. 約 30 秒後頻道會出現「測試通知：Teams 連線成功」，卡片上會寫是哪個分類。執行結果頁也會列出每個分類有沒有設定 webhook 與信箱。

測試卡片不受「只發特定分類」限制；正式通知會受限制（見最後一節）。

## 調整通知對象（手機可用）
1. 開 https://github.com/auocorphr/compliance-calendar/issues/new?template=notify-owner.yml
2. 選法令分類，只填要改的欄位（owner、副本的名字或職稱），留空的維持原設定，填 `-` 代表清空。表單是公開的，不要填信箱。
3. 按 **Create**（Submit new issue）。約 1 分鐘後表單下方會回覆改了什麼，並自動關閉。

只有 repo 管理者送出的表單會生效。欄位裡有信箱時不會修改，會回覆原因。

## 網站上的權責分工表（R&R）
網站「通知對象設定」頁的表格是固定的權責分工說明，內容在 `site/rr.csv`，和 Teams 實際通知對象（`config/notify.json`）分開管理。

1. 開 https://github.com/auocorphr/compliance-calendar/edit/main/site/rr.csv （網站上「編輯這張表」按鈕也會開到這裡）。
2. 一行一列，欄位用逗號分開；第一行是欄位名稱，可以自己增減欄位。內容本身有逗號時，用雙引號把那一格包起來。
3. 按 **Commit changes**，約 1 分鐘後網站自動更新。

## 標註 owner 與副本（選用）
設定信箱的人會在卡片上被 @，並收到 Teams 通知。repo 是公開的，所以信箱只放 GitHub secret，不寫進檔案、表單或執行紀錄。

1. 開 https://github.com/auocorphr/compliance-calendar/settings/secrets/actions/new
2. Name 填下表的名稱。
3. Secret 填兩行，信箱用 Teams 登入帳號，多人用分號分開（可直接貼 Outlook 收件人）：

```
owner: a@example.com; b@example.com
副本: c@example.com; d@example.com
```

| 法令分類 | Secret 名稱 |
|---|---|
| 工資與薪酬 | `TEAMS_EMAILS_WAGE` |
| 工時與假勤 | `TEAMS_EMAILS_LEAVE` |
| 社會保險 | `TEAMS_EMAILS_INSURANCE` |
| 退休與年金 | `TEAMS_EMAILS_PENSION` |
| 稅務與扣繳 | `TEAMS_EMAILS_TAX` |
| 福利與獎酬 | `TEAMS_EMAILS_BENEFIT` |
| 職業安全衛生 | `TEAMS_EMAILS_SAFETY` |
| 招募與特定人員進用 | `TEAMS_EMAILS_HIRING` |
| 外國人與身心障礙者進用 | `TEAMS_EMAILS_REGULATED` |
| 兵役與替代役 | `TEAMS_EMAILS_MILITARY` |
| 職場平權與申訴 | `TEAMS_EMAILS_EQUALITY` |

- 只有一方要 @ 時，只寫那一行。沒設定的分類，卡片只寫名字、不 @。
- `config/notify.json` 的名字和信箱人數相同時，依順序配對；不同時，卡片寫成「窗口名稱（@帳號、@帳號）」。
- GitHub 不會顯示已存的內容，要換人時請整份重貼。
- 要確認能不能 @，發測試卡片時勾選「測試卡片實際 @ owner 與副本」，對方會收到通知。

## 檔案
| 檔案 | 用途 |
|---|---|
| `config/notify.json` | 分類 → owner、副本的名稱，webhook 與信箱的 secret 名稱；計薪週設定 |
| `data/alerts.json` | 法令異動清單（爬蟲寫入，也可手動新增） |
| `data/notified.json` | 已發送紀錄，由 Actions 自動更新 |
| `tools/notify_teams.py` | 產生並發送卡片；`--dry-run` 只印出卡片 |
| `.github/workflows/notify-teams.yml` | 每日排程與手動測試 |

截止日目前只扣除週末，未扣國定假日。

## 只發特定分類、強制推播

- `config/notify.json` 的 `only_categories.categories` 填分類名稱（例如 `["兵役與替代役"]`），Teams 就只發這些分類的通知與施行前提醒；其他分類先略過、不記錄，改回 `[]` 後會補發。
- `force_send.dates` 填日期（台北時間），當天 08:00 的排程不論有無新的法規更新，都會強制推播一次目前追蹤中的法令，同一天只發一次。
- GitHub 排程常會晚幾分鐘到半小時才執行，08:00 是排定時間，不是準確送達時間。
