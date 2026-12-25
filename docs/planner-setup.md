# 一鍵建立 Planner 任務：設定步驟

在網站的「法令異動提醒」按「建立調整任務」，就會在 Teams 的 Planner 建立一筆任務，帶入法令名稱、截止日、處理清單和官方來源，並指派給該分類的窗口。

**流程只要建一次，所有法令共用。** 之後換貯體、換窗口，都在網站的「Planner 連線設定」改，不用再開 Power Automate。

運作方式：網站 → Power Automate 流程 → Planner 計畫中該分類的貯體。貯體對應與窗口信箱存在你自己的瀏覽器，按下按鈕時才送到你的流程。

> **不要把窗口信箱、流程網址或設定碼寫進這個 repo 或 issue**，這些地方都是公開的。流程網址等同鑰匙，拿到的人都能用流程擁有者的權限建立任務。

建議用電腦操作。下面以英文介面、新版設計工具（New designer）為準，括號內是中文說明。

同樣的步驟也在網站的「Planner 連線設定」→「怎麼建立流程、取得網址」，運算式可以直接按「複製」。

## 已經有流程的人：補上貯體對應
Plan Id 可以維持從選單選好的計畫，不用改。
1. 照第 3 節在 Create a task 前面加上 **List buckets** 和 **Filter array**。
2. 改 **Create a task** 的兩格：Bucket Id 和 Assigned User Ids，先清掉原本的內容再貼。
3. 按 **Save**，再做第 4 節。

Compose 用不到了，確認可用之後可以刪除。

## 1. 建立 Planner 計畫和貯體
建議在團隊的「一般」頻道建一個共用計畫，每個法令分類一個貯體，主管可以一次看到全部進度。
1. 在「一般」頻道上方按「＋」，選 **Planner**，建立計畫。請用**基本計畫**，Planner 連接器不支援進階（Premium）計畫。
2. 在計畫裡為每個分類新增貯體，例如「替代役法規」。
3. 建立流程的人和窗口，都要是這個團隊的成員。

也可以每個頻道各用一個計畫，Plan Id 改填運算式。私人頻道（有鎖頭圖示）的計畫能不能寫入還沒有實際驗證過，請先用第 4 節的「測試」確認。

## 2. 建立流程
1. 開 https://make.powerautomate.com ，選 **Create** → **Automated cloud flow**（自動化雲端流程），按 **Skip**（跳過）進入空白流程。
2. 新增觸發程序，搜尋 `webhook`，選 Microsoft Teams 的 **When a Teams webhook request is received**。
   - 搜尋不到時，改從 Teams 的「工作流程」新增：開始條件選 Teams 的**收到 Webhook 要求時**，再從動作選單最下方按「使用 Power Automate 建置以查看更多動作」，就會進到完整編輯器。
3. **Who can trigger the flow?** 選 **Anyone**（任何人）。預設可能是「我的租用戶中的任一使用者」，要改掉；其他選項需要登入驗證，網站無法使用。
4. 先繼續第 3 節加上動作，儲存後才會產生網址。

## 3. 加上 Planner 動作
表中的運算式要點欄位旁的 **fx** 貼上，再按 Add，不要直接打在欄位裡，也不用加 `@{ }`。貼好後會變成一個小方塊。看不到的欄位，請在 **Advanced parameters** 勾選。

**動作一：List buckets（列出貯體）**

| 欄位 | 填入 |
|---|---|
| Group Id、Plan Id | 和動作三的 Create a task 填一樣的內容 |

**動作二：Filter array（篩選陣列）**，用貯體名稱找出對應的那一個

| 欄位 | 填入 |
|---|---|
| From | `body('List_buckets')?['value']` |
| Filter Query 左邊 | `item()?['name']` |
| 中間 | is equal to |
| Filter Query 右邊 | `triggerBody()?['attachments']?[0]?['content']?['task']?['bucket']` |

**動作三：Create a task（建立工作）**

| 欄位 | 填入 |
|---|---|
| Group Id | 從選單選任一個你所屬的團隊 |
| Plan Id | 只用一個計畫：直接從選單選。要分到不同計畫：選 **Enter custom value**，再用 fx 貼 `triggerBody()?['attachments']?[0]?['content']?['task']?['plan']` |
| Title | `triggerBody()?['attachments']?[0]?['content']?['task']?['title']` |
| Bucket Id | 選 **Enter custom value**，再用 fx 貼 `first(body('Filter_array'))?['id']` |
| Due Date Time | `triggerBody()?['attachments']?[0]?['content']?['task']?['due']` |
| Assigned User Ids | `triggerBody()?['attachments']?[0]?['content']?['task']?['assignees']` |

**動作四：Update task details（更新工作詳細資料）**

| 欄位 | 填入 |
|---|---|
| Task Id | 把選單捲到最底，選 **Enter custom value**，再用 fx 貼 `outputs('Create_a_task')?['body/id']` |
| Description | `triggerBody()?['attachments']?[0]?['content']?['task']?['notes']` |
| Checklist | 先按欄位右側圖示切換成輸入整個陣列，再填 `triggerBody()?['attachments']?[0]?['content']?['task']?['checklist']` |

Task Id 不要選清單裡的名稱，否則會改到別的工作，或出現 `NotFound`。

按 **Save**，再點開觸發程序，複製產生的網址。

## 4. 在網站設定分類對應
開網站的「法令異動提醒」→「Planner 連線設定」：
1. **流程網址**：貼上剛才複製的網址。
2. **Planner 計畫**：流程的 Plan Id 已經選好計畫的話留空。要分到不同計畫時，每個計畫加一列，填名稱並貼上計畫連結（計畫名稱旁「⋯」選單裡的複製連結）。
3. **各分類**：填貯體名稱和窗口信箱。貯體名稱要和 Planner 上的完全一樣，例如「兵役與替代役」填「替代役法規」；留空就找和分類同名的貯體。信箱多人用分號分開。
4. 按「測試」，確認任務出現在正確的貯體。測試任務沒有負責人，不會通知窗口。
5. 按「儲存」。

要在手機或其他裝置使用，展開最下方的「搬到其他裝置」，按「複製設定碼」，到另一個裝置貼上並套用。設定碼包含流程網址和窗口信箱，請只傳給自己或負責的同事。

## 沒有出現任務時
| 看到的狀況 | 處理 |
|---|---|
| 網站顯示代碼 401 或 403 | 觸發程序的 Who can trigger the flow? 改成 Anyone，儲存後再試 |
| 網站顯示「無法確認是否送達」 | 先看流程的執行歷程，空的表示沒有送到 |
| 網站顯示已送出或「流程已收到」，但沒有任務 | Teams 可能要幾分鐘才會顯示，先等一下，不要重按。還是沒有的話，開流程的執行歷程（Run history），點紅色步驟看錯誤 |
| 任務在「沒有貯體」 | 網站填的貯體名稱和 Planner 上的不一樣，或 List buckets 選了別的計畫 |
| 任務都跑到同一個貯體 | Create a task 的 Bucket Id 還是固定的內容，要改成上面的運算式 |
| 任務沒有負責人 | 檢查網站設定裡該分類有沒有填信箱，以及對方是不是該頻道成員 |

## 日常使用
- 每個裝置、每個瀏覽器各設定一次，可以用設定碼搬過去。iPhone 建議從加到主畫面的圖示開啟；只用 Safari 時，太久沒開網站，設定可能會被系統清除。
- 網站顯示「任務已送出」代表流程已收到，不代表 Planner 一定建立成功。沒看到任務時，請查流程的執行歷程。
- 同一個裝置送過的法令，再按會先詢問。不同裝置之間不會互相知道，可能重複建立。
- 換窗口、貯體或計畫時，在網站的「Planner 連線設定」改，其他裝置再套用一次新的設定碼。
- 網址外流時，刪除觸發程序後重新加入並儲存，取得新網址，再到各裝置更新。

## 給維護者
- 按鈕與設定畫面在 `tools/build-site.py` 的 `task`，任務內容在 `design/Main.dc.html` 的 `createTask`。
- 網站內的步驟在 `task` 的 `guide()`，改這份文件時要一起改。
- 分類清單在 `task` 的 `CATS`，新增法令分類時要一起加。
- `alertDefs` 每則可加 `dueDate`（YYYY-MM-DD）；沒有就不帶截止日。
- 任務資料放在 Adaptive Card 的 `content.task`，因為該觸發程序只接受卡片格式。參考 [Teams 連接器](https://learn.microsoft.com/connectors/teams)與 [Planner 連接器](https://learn.microsoft.com/connectors/planner)。
