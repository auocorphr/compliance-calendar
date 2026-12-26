# 法遵行事曆（Compliance Calendar）

以行事曆為核心的人資法遵平台。依使用者設定的需求，定期爬取**政府網站**（*.gov.tw）上的法令公告與立法進度。當法規異動需要調整薪資或福利時，提醒對應的 owner，並排入公司的薪資週期。

## 目前進度
- [x] 網站畫面：`design/`
- [x] 近六個月（2026/6–12）真實法令異動，全部來自政府網站（資料更新至 2026-12-26；每天檢查官方網站，確認後更新）
- [ ] 爬蟲與資料模型
- [ ] 行事曆訂閱（.ics）
- [x] Teams 通知：每日檢查，依分類通知 owner（設定方式見 [docs/teams-setup.md](docs/teams-setup.md)）

## 主要功能
| 區塊 | 頁簽 | 用途 |
|---|---|---|
| 總覽 | 行事曆總覽 | 可往前往後切換月份（2026/1–2027/12）；國定假日依人事行政總處辦公日曆表；法令期限、調整截止日、計薪週、付薪日（截止日與付薪日遇假日提前到前一個上班日）；可用 .ics 訂閱 |
| 法令追蹤 | 法令異動提醒 | 已公布或發布的法規，計算受影響人員與可能溢發金額；另列薪資福利課稅與免稅規定。可依分類篩選，一則法令可屬於多個分類 |
| 法令追蹤 | 法案立法追蹤 | 法律案（一讀到施行）與行政命令（預告到施行）的進度 |
| 設定 | 通知對象設定 | 依法規分類指定主要 owner 與副本 |
| 設定 | 爬取監控需求 | 監控網站、關鍵字、頻率，至少回溯 3 年 |

詳細需求見 [docs/requirements.md](docs/requirements.md)，資料來源見 [docs/data-sources.md](docs/data-sources.md)。

## 網站畫面
`design/Main.dc.html` 是 Claude Design 畫布的原始檔，需要在該畫布中開啟。

`site/index.html` 是可單獨開啟的版本，用瀏覽器直接打開即可，電腦與手機都能看（寬度 760px 以下時，左側選單改為頂部可橫向滑動的頁簽）。線上版：https://auocorphr.github.io/compliance-calendar/ （每次 `site/` 有變更並合併到 main，GitHub Actions 會自動重新部署）。

網站右上角有「?」（使用引導，第一次開啟會自動出現，關閉後不再自動出現）和太陽圖示（切換夜間模式，會記住選擇）。這兩個功能寫在 `tools/build-site.py` 裡。

網站 icon 與分享預覽圖（貼連結到 LINE、iMessage、Teams 時顯示的卡片）放在 `site/assets/`，標籤也寫在 `tools/build-site.py` 的 `<head>`。改了 `site/assets/icon.svg` 或預覽圖文字後，執行 `node tools/make-share-images.js` 重新產生 PNG。

修改原始檔後重新產生：

```
python3 tools/build-site.py design/Main.dc.html site/index.html
```
