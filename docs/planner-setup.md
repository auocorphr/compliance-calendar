# 一鍵建立 Planner 任務：設定步驟

在網站的「法令異動提醒」按「建立調整任務」，就會在 Teams 的 Planner 建立一筆任務，帶入法令名稱、截止日、處理清單和官方來源，並指派給該分類的窗口。

運作方式：網站 → Power Automate 流程 → Planner。網站只送出**法令分類**，窗口信箱只寫在流程裡。

> **不要把窗口信箱或流程網址寫進這個 repo、issue 或網站**，這些地方都是公開的。流程網址等同鑰匙，拿到的人都能建立任務。

建議用電腦操作。下面以英文介面、新版設計工具（New designer）為準，括號內是中文說明。

## 1. 建立 Planner 計畫
1. 在 Teams 團隊的「一般」頻道上方按「＋」，選 **Planner**，建立新計畫，例如「法遵調整任務」。
2. 請用**基本計畫**，Planner 連接器不支援進階（Premium）計畫。
3. 所有窗口都要是這個團隊的成員，才能順利指派。
4. 請不要建在私人頻道（有鎖頭圖示）。流程能不能寫入私人頻道的計畫還沒有確認。

## 2. 建立流程並先測連線
1. 開 https://make.powerautomate.com ，選 **Create** → **Automated cloud flow**（自動化雲端流程），按 **Skip**（跳過）進入空白流程。
2. 新增觸發程序，搜尋 `webhook`，選 Microsoft Teams 的 **When a Teams webhook request is received**。
   - 搜尋不到時，改從 Teams 的「工作流程」新增：開始條件選 Teams 的**收到 Webhook 要求時**，再從動作選單最下方按「使用 Power Automate 建置以查看更多動作」，就會進到完整編輯器。
3. **Who can trigger the flow?** 選 **Anyone**（任何人）。預設可能是「我的租用戶中的任一使用者」，要改掉；其他選項需要登入驗證，網站無法使用。
4. 新增動作 **Compose**（撰寫），**不要改名**，在 Inputs 貼上下面的對照表，把信箱換成 Teams 登入帳號。多人用分號分開，雙引號要保留。還沒決定的分類先填自己的信箱；留空的話，任務可能沒有負責人。

```json
{
  "測試": "你自己的信箱",
  "工資與薪酬": "",
  "工時與假勤": "",
  "社會保險": "",
  "退休與年金": "",
  "稅務與扣繳": "",
  "福利與獎酬": "",
  "職業安全衛生": "",
  "招募與特定人員進用": "",
  "兵役與替代役": "",
  "職場平權與申訴": ""
}
```

5. 儲存流程，再點開觸發程序，複製產生的網址。
6. 開網站的「法令異動提醒」→「Planner 連線設定」，貼上網址，按「儲存並送測試任務」。
7. 看到「流程已收到」，且流程的執行歷程多一筆，就表示連線成功。這時還不會有任務，繼續下一步。如果顯示「無法確認是否送達」而且執行歷程是空的，表示瀏覽器被擋下，先停在這裡，不用做第 3 步。

## 3. 加上 Planner 動作
表中的運算式要點欄位旁的 **fx** 貼上，再按 Add，不要直接打在欄位裡。貼的時候不用加 `@{ }`。貼好後會變成一個小方塊。看不到的欄位，請在 **Advanced parameters** 勾選。

**動作一：Create a task（建立工作）**，加在 Compose 下面

| 欄位 | 填入 |
|---|---|
| Group Id、Plan Id | 從選單選團隊與計畫 |
| Title | `triggerBody()?['attachments']?[0]?['content']?['task']?['title']` |
| Bucket Id | 從選單選貯體，例如「待辦事項」。留空的話，任務會出現在「沒有貯體」 |
| Due Date Time | `triggerBody()?['attachments']?[0]?['content']?['task']?['due']` |
| Assigned User Ids | `outputs('Compose')?[triggerBody()?['attachments']?[0]?['content']?['task']?['category']]` |

如果 Compose 改過名，把 `Compose` 換成新名稱，空格改成底線。如果執行時出現無法對字串選取屬性的錯誤，把 `outputs('Compose')` 換成 `json(string(outputs('Compose')))`。

先按 **Save**，回網站按「儲存並送測試任務」，確認 Planner 出現「連線測試，可以刪除」且指派給你，再做動作二。

**動作二：Update task details（更新工作詳細資料）**，加在 Create a task 下面

| 欄位 | 填入 |
|---|---|
| Task Id | 見下方說明，貼 `outputs('Create_a_task')?['body/id']` |
| Description | `triggerBody()?['attachments']?[0]?['content']?['task']?['notes']` |
| Checklist | 先按欄位右側圖示切換成輸入整個陣列，再填 `triggerBody()?['attachments']?[0]?['content']?['task']?['checklist']` |

**Task Id 要這樣填：** 這個欄位點開是下拉選單，一開始沒有 fx。
1. 把選單捲到最底，選 **Enter custom value**（輸入自訂值）。
2. 這時才會出現 fx，點開貼上 `outputs('Create_a_task')?['body/id']`，按 Add。欄位會顯示「Id」小方塊。
3. 不要選清單裡的名稱。選到別的工作會改到那一筆；填成計畫名稱會出現 `NotFound`。

按 **Save** 後再送一次測試任務。打開任務，有說明和檢查清單就完成了。

## 沒有出現任務時
| 看到的狀況 | 處理 |
|---|---|
| 網站顯示代碼 401 或 403 | 觸發程序的 Who can trigger the flow? 改成 Anyone，儲存後再試 |
| 網站顯示「無法確認是否送達」 | 先看流程的執行歷程，空的表示沒有送到 |
| 網站顯示「流程已收到」，但沒有任務 | 開流程的執行歷程（Run history），點紅色步驟看錯誤 |
| 任務沒有負責人 | 檢查 Compose 裡該分類有沒有填信箱，以及對方是不是團隊成員 |

## 日常使用
- 每個裝置、每個瀏覽器各設定一次網址。iPhone 建議從加到主畫面的圖示開啟；只用 Safari 時，太久沒開網站，設定可能會被系統清除。
- 網站顯示「任務已送出」代表流程已收到，不代表 Planner 一定建立成功。沒看到任務時，請查流程的執行歷程。
- 同一個裝置送過的法令，再按會先詢問。不同裝置之間不會互相知道，可能重複建立。
- 換窗口時，只要改流程裡 Compose 的對照表。
- 網址外流時，刪除觸發程序後重新加入並儲存，取得新網址，再到各裝置更新。

## 給維護者
- 按鈕與設定畫面在 `tools/build-site.py` 的 `task`，任務內容在 `design/Main.dc.html` 的 `createTask`。
- `alertDefs` 每則可加 `dueDate`（YYYY-MM-DD）；沒有就不帶截止日。
- 任務資料放在 Adaptive Card 的 `content.task`，因為該觸發程序只接受卡片格式。參考 [Teams 連接器](https://learn.microsoft.com/connectors/teams)與 [Planner 連接器](https://learn.microsoft.com/connectors/planner)。
