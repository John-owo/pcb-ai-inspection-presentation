# AI-Powered PCB Visual Inspection — English final presentation

英文課期末小組報告（商業提案）：說服電子製造工廠先在**一條產線**試行 AI 視覺檢測。
本資料夾包含完整 HTML 簡報、可分段操作的 3D 產線展示、檢測軟體概念 Demo、講稿對應、時間分配、查證紀錄與 PDF 備份。

## 1. 上台怎麼用（最重要）

| 情境 | 做法 |
|---|---|
| **正式報告（建議）** | 雙擊 `output/deck/start_presentation.bat` → 自動開啟 `http://localhost:8765/index.html`。保持那個黑色 PowerShell 視窗開著。按 `F` 全螢幕。 |
| 沒辦法跑 .bat | 直接雙擊 `output/deck/index.html`（file://）。全部投影片、3D 展示與檢測畫面 Demo 都能用（Part C 完全不需要伺服器或網路）。 |
| 筆電／瀏覽器出問題 | 開 `output/AI_Powered_PCB_Visual_Inspection_backup.pdf`（跟現場一樣的產線藍圖樣式，每頁都是動畫跑完的靜態圖；第 10 頁停在「AI double-checks」這一站，第 11 頁是檢測畫面的最終狀態）。 |
| 只要看 3D 影片 | `output/animation/line_walkthrough.mp4`（無字幕的乾淨版）；舊版一鏡到底動畫 `pcb_workflow.mp4` 也還在，但簡報已不用。 |

伺服器不需要安裝任何東西（Windows 內建 PowerShell 的 HttpListener），也不需要網路。`-ExecutionPolicy Bypass` 只套用在那一個 PowerShell 程序，不會改系統設定。
若 8765 埠被佔用：`powershell -NoProfile -ExecutionPolicy Bypass -File output\deck\serve.ps1 -Port 8790`。

### 鍵盤
| 鍵 | 功能 |
|---|---|
| `→` `Space` `PgDn` / `←` `PgUp` | 下一步／上一步（簡報筆可用） |
| `F` | 全螢幕 |
| `P` | 講者視窗（目前頁、下一頁、逐頁講稿、計時器）— 只在講者螢幕顯示 |
| `O` | 全部投影片總覽（點選跳頁） |
| `12` 再按 `G` | 跳到第 12 頁 |
| `B` | 黑畫面 |
| 3D 展示（10） | 按 4 次 `→`，每按一次鏡頭在畫框裡移到下一站（約 3 秒），左邊文字立刻換，可以邊移邊講；移動中再按 `→` 直接到站；`←` 立刻回上一站 |
| 檢測畫面（11） | 按 1 次 `→`，所有 AI 判斷結果一次出現 |
| 板子去向（12） | 一進頁鏡頭自己拉遠（約 4 秒），不用按 |

講者視窗需要允許彈出視窗；若被擋，瀏覽器網址列右側點「允許」。

## 2. 交付內容

```
README.md                    本說明
sources/                     原始輸入（唯讀）：handoff（含四位講稿原文）、D 的參考 PDF
presentation/                簡報原始碼（可直接開啟、可編輯）
  index.html                 全部投影片 + 每頁 speaker notes（<aside class="notes">）
  css/deck.css               design system（tokens、字體、元件）
  css/slides.css             各頁版面
  js/deck.js                 簡報引擎（換頁、builds、講者視窗、總覽、列印模式）
  css/partc.css              Part C（第 9–12 頁）：流程圖、3D 畫面卡片、檢測畫面卡片
  js/walk.js                 3D 畫面卡片（第 10、12 頁；每按一次 → 播一小段加速的運鏡，沒有影片時改用靜態圖）
  js/hmi.js                  檢測畫面概念 Demo（腳本化結果，明確標示為模擬）
  js/walk-data.js / hmi-data.js   由 animation/encode_walk.py、build_demo_assets.py 產生
  yolo_demo_legacy.html      舊的 YOLO 真模型 Demo（保留備詢，不在正式簡報內；js/demo.js、demo-data.js、vendor/ort/）
  serve.ps1 / start_presentation.bat   離線本機伺服器
  fonts/ media/              本機字型、圖片、3D 影片（media/walk/）、檢測畫面圖（media/hmi/），全部離線
  partials/icons.svg         圖示原始檔（已內嵌在 index.html）
assets/                      PDF 頁面渲染、D 的原圖、3D renders 原檔、字型 TTF
animation/                   Blender 3D 原始工程（.blend + 建場景／算圖腳本；demo_flags.py 定義檢測畫面的警報與結果）
demo/model/                  舊的 YOLO 模型（DeepPCB）：訓練／評估／匯出腳本、ONNX、MODEL_CARD（保留，不在簡報內）
docs/                        查證、來源、講稿對應、時間表、QA 報告、設計系統
tools/                       建置與檢查腳本（截圖/PDF、時間計算、輸出打包）
output/                      最終交付：deck/（乾淨副本）、PDF、縮圖、動畫 MP4、docs
```

## 2.5 在學校筆電上修改（GitHub repo）
1. 取得：`git clone` 這個 repo。
2. 直接看簡報：雙擊 `presentation/index.html` 就能完整使用（含 3D 展示與檢測畫面）。
3. 改內容與排版：
   - 文字與講稿：`presentation/index.html`（每頁一個 `<section>`，講稿在 `<aside class="notes">`；A、B、D 逐字保留組員原稿，不要改寫；C 的第 9–12 頁是你自己的講稿）。
   - Part C：`presentation/css/partc.css`、`js/walk.js`（3D 停點；標籤位置在 index.html 的 `data-off`）、`js/hmi.js`（檢測畫面）。警報內容改 `animation/demo_flags.py` 後執行 `python animation/build_demo_assets.py`（close-up 圖要重算時需 Blender）。
   - 白底投影片排版：`presentation/css/slides.css`；藍圖卡片的樣式：`presentation/css/line.css`、`presentation/css/dark.css`。
   - 產線場景（站點、機台）：`presentation/js/line.js`；哪一頁在哪一站：`presentation/js/deck.js` 的 `STATION_OF`。
4. 改完存檔、重新整理瀏覽器就看得到；確認好再 `git add -A`、`git commit`、`git push`。
5. 只有要重出 PDF、跑測試或重算動畫時才需要第 3 節的工具（Python 3.12 + Playwright + Edge；動畫需要 Blender 4.0）。

## 3. 重新建置

```powershell
# 1) 從 demo/model 與 animation/output 同步素材並產生乾淨的 output/deck
tools\.venv\Scripts\python.exe tools\build_output.py
# 2) 實際渲染每一頁 → output/stills、contact_sheet.jpg、PDF 備份（使用本機 Edge）
tools\.venv\Scripts\python.exe tools\shoot.py output\deck output\stills
# 3) 依講稿字數重算每頁時間、更新 docs/rehearsal_run_sheet.md 與 speaker notes 文件
tools\.venv\Scripts\python.exe tools\timing.py
```
`tools/.venv` 建立方式：`uv venv tools/.venv --python 3.12` 後 `uv pip install --python tools/.venv/Scripts/python.exe playwright pillow pymupdf`（Playwright 使用本機 Edge，不另外下載瀏覽器）。
3D 重新算圖（含 3D 展示影片、停點靜態圖、檢測畫面板子圖）：`cd animation` 後 `python render.py --clean --no-stills --no-composite`（約 10 分鐘），細節見 `animation/README.md`；舊模型重新訓練見 `demo/model/MODEL_CARD.md`。

## 4. 技術決策（摘要）

- **簡報框架：自建原生 HTML/CSS/JS，未採用 open-slide。** 已實測 open-slide v2.0.1：`npm run build` 產出的是 `/assets/…` 絕對路徑 + ES module 的 Vite 網站（1.4 MB bundle），無法用 file:// 直接開啟，且內建 Google Fonts 載入器；嵌入影片、互動 Demo 與 ONNX 推論也需額外驗證。原生實作可同時支援 file:// 與 localhost、完全離線、零建置步驟，並可完整控制影片與 Demo。
- **3D：Blender 4.0.2 程序化建模 + EEVEE 算圖。** 同一段乾淨算圖切成停點，放在藍圖卡片的畫框裡播：講者每按一次 → 播一小段加速的運鏡（約 3 秒）並停在下一站，旁邊的說明文字在按下時就換好，講者不必等鏡頭停下。標註用 HTML 疊在上面（可改字、不會糊）；每個停點也有靜態圖，影片放不了時照樣能講。
- **Demo：檢測軟體概念展示（2026-12-16 改版）。** 這是英文課的商業提案，重點是方案本身：AI 輔助既有 AOI、複核每個 AOI 警報、減少誤報與人工複檢，人員與最終 QA 關卡不變。檢測畫面用的是 3D 產線上同一片板子（缺件 R4、偏移 C22、U1 錫橋），結果是腳本化的，畫面標題列與狀態列都明確標示「Concept demo · simulated results」「No AI model is running here」。
- **舊的真模型保留備詢：** YOLO11n 以 DeepPCB 訓練（裸板銅箔瑕疵，與組裝瑕疵不同），mAP50 0.960；在 `presentation/yolo_demo_legacy.html` 仍可即時推論，但不在正式簡報內。詳見 `demo/model/MODEL_CARD.md`。
- **Design system v2「QA report」：** 工程品質報告風格；顏色只來自工廠三色燈（綠＝通過、琥珀＝待複檢、紅＝缺陷）；字體 **Barlow**（工業標示風格 grotesk，OFL，自 google/fonts 官方 GitHub 下載，本機 TTF）。見 `docs/design-system.md`。

## 5. 需要組員確認的事項
見 `docs/claim_review.md`（含中文摘要）與 `docs/QA_report.md`。A、B、D 的講稿原文未改；沒有來源的數字不顯示在投影片上，只在講者備註中標示 FLAG。C 的講稿已依新版展示改寫（見 `docs/demo_runbook.md`）。

## 6. 已刪除的中間檔（2026-12-15，經擁有者同意）
- `animation/frames/`（約 2.0 GB 算圖影格）：2026-12-16 為新版 3D 展示已重新算出（不進 git）；在新電腦上要重出影片需完整重跑算圖。
- `demo/model/work/`（約 1.5 GB：虛擬環境、DeepPCB 資料、訓練紀錄）：重新訓練需依 `demo/model/MODEL_CARD.md` 第 9 節重建。訓練結果摘要仍保留在 `demo/model/training/`。

## 7. 藍圖流水線模式（預設）
整份簡報是一條以工程藍圖畫成的流水線（等角插畫、深藍格線底、白色線稿），輸送帶上的板子一直在流動：
- 起點顯示標題；按 →，鏡頭沿線開到下一站停下，該站機台**彈出簡報卡**（黃色虛線連回機台）。
- 同一站內再按 → 只換卡片內容；講完該站，卡片收回機台，鏡頭開往下一站。
- 站點：起點（標題）→ 1 進料（A 開場 2–4）→ 2 AOI 檢查（B 問題 5–8）→ 3 AI 複核站（C 解決方案 9–12，四頁都是卡片：流程圖、3D 畫面、檢測畫面、板子去向）→ 4 人工複檢（D 效益 13–20）→ 5 品管關卡（A 結論 21–22）→ 終點出貨（Thank you）。
- 每張簡報卡畫成一張藍圖圖紙：格線底、雙線圖框、上緣刻度，底部是圖紙的「標題欄」（站名、頁名、講者、第幾張）；卡片打開時，場景裡的站名牌會淡出，改由標題欄顯示。
- 換頁：同一站內是舊頁滑出、新頁滑入各一次（2026-12-16 修正原本會閃兩下的問題）。
- 底部黃色進度點顯示目前在第幾站。3D 畫面與檢測畫面都只用 → 操作。
- 程式：`presentation/js/line.js`（藍圖場景與鏡頭）、`presentation/css/line.css`、`presentation/css/dark.css`（卡片內深色配色）、`presentation/js/deck.js`（站點對應 `STATION_OF`）。
- 簡報卡是投影片的 80%，文字會比全螢幕小一點；若教室投影太小，網址加 `?classic` 回到一般全螢幕投影片。PDF 備份是產線藍圖樣式（`tools/shoot.py output/deck --line`）；講者視窗是一般白底投影片。
- 實際播放預覽：`output/line_preview.mp4`（1 分 04 秒）；各站截圖在 `output/line_stills/`。
- 早先的方向 Demo 在 `output/prototype/`。
