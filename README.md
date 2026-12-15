# AI-Powered PCB Visual Inspection — English final presentation

英文課期末小組報告（商業提案）：說服電子製造工廠先在**一條產線**試行 AI 視覺檢測。
本資料夾包含完整 HTML 簡報、3D 動畫、可操作的 AI 瑕疵檢測 Demo、講稿對應、時間分配、查證紀錄與 PDF 備份。

## 1. 上台怎麼用（最重要）

| 情境 | 做法 |
|---|---|
| **正式報告（建議）** | 雙擊 `output/deck/start_presentation.bat` → 自動開啟 `http://localhost:8765/index.html`。保持那個黑色 PowerShell 視窗開著。按 `F` 全螢幕。 |
| 沒辦法跑 .bat | 直接雙擊 `output/deck/index.html`（file://）。全部投影片、影片都能用；Demo 會自動切成「RECORDED real model output」並清楚標示。 |
| 筆電／瀏覽器出問題 | 開 `output/AI_Powered_PCB_Visual_Inspection_backup.pdf`（每頁靜態圖，影片頁為分鏡圖、Demo 頁為已錄製結果）。 |
| 只要播動畫 | `output/animation/pcb_workflow.mp4`（1080p）或 `pcb_workflow_720p.mp4`。 |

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
| 影片頁（10） | `Enter` 播放／暫停、`R` 重播；播放中按 `→` 會先暫停，再按一次才換頁 |
| Demo 頁（12） | `1–4` 選板、`Enter` 執行、`C` 清除、`T` 顯示資料集標註 |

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
  js/media.js                動畫頁播放控制與 fallback
  js/demo.js                 AI Demo（onnxruntime-web 推論 + 錄製結果 fallback）
  js/demo-data.js            由 tools/build_output.py 從 demo/model 產生
  serve.ps1 / start_presentation.bat   離線本機伺服器
  fonts/ vendor/ort/ media/  本機字型、ONNX Runtime Web、圖片影片模型（全部離線）
  partials/icons.svg         圖示原始檔（已內嵌在 index.html）
assets/                      PDF 頁面渲染、D 的原圖、3D renders 原檔、字型 TTF
animation/                   Blender 3D 動畫原始工程（.blend + 建場景／算圖／合成腳本）
demo/model/                  AI 模型：訓練／評估／匯出腳本、ONNX、樣本、錄製輸出、MODEL_CARD
docs/                        查證、來源、講稿對應、時間表、QA 報告、設計系統
tools/                       建置與檢查腳本（截圖/PDF、時間計算、輸出打包）
output/                      最終交付：deck/（乾淨副本）、PDF、縮圖、動畫 MP4、docs
```

## 2.5 在學校筆電上修改（GitHub 私人 repo）
1. 取得：`git clone` 這個私人 repo（只有你的帳號看得到；第 15 頁 Siemens 照片限課堂使用，**不要把 repo 改成公開**）。
2. 直接看簡報：雙擊 `presentation/index.html`（Demo 會用預錄的真實模型輸出）；要讓 AI 在瀏覽器裡即時辨識，執行 `presentation/start_presentation.bat`。
3. 改內容與排版：
   - 文字與講稿：`presentation/index.html`（每頁一個 `<section>`，講稿在 `<aside class="notes">`，逐字保留組員原稿，不要改寫）。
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
動畫重新算圖見 `animation/README.md`；模型重新訓練見 `demo/model/MODEL_CARD.md`。

## 4. 技術決策（摘要）

- **簡報框架：自建原生 HTML/CSS/JS，未採用 open-slide。** 已實測 open-slide v2.0.1：`npm run build` 產出的是 `/assets/…` 絕對路徑 + ES module 的 Vite 網站（1.4 MB bundle），無法用 file:// 直接開啟，且內建 Google Fonts 載入器；嵌入影片、互動 Demo 與 ONNX 推論也需額外驗證。原生實作可同時支援 file:// 與 localhost、完全離線、零建置步驟，並可完整控制影片與 Demo。
- **3D 動畫：Blender 4.0.2（本機已安裝）程序化建模 + EEVEE 算圖**，UI 疊圖（擷取畫面、框選、狀態）以 Python/Pillow 合成後用 ffmpeg 編成 H.264 MP4。
- **AI Demo：真模型。** YOLO11n 以公開 DeepPCB 資料集在 CPU 上訓練（16 epochs，1.5 小時），匯出 ONNX，在瀏覽器以 onnxruntime-web（WASM）即時推論；示範影像取自未參與訓練的官方 test split。Held-out test：mAP50 0.960；在 conf 0.5 下 precision 0.906、recall 0.933；但 31% 的無缺陷板仍會誤報（多為鑽孔被當成 pin-hole）。詳見 `demo/model/MODEL_CARD.md`。
- **Design system v2「QA report」：** 工程品質報告風格；顏色只來自工廠三色燈（綠＝通過、琥珀＝待複檢、紅＝缺陷）；字體 **Barlow**（工業標示風格 grotesk，OFL，自 google/fonts 官方 GitHub 下載，本機 TTF）。見 `docs/design-system.md`。

## 5. 需要組員確認的事項
見 `docs/claim_review.md`（含中文摘要）與 `docs/QA_report.md`。講稿原文一律未改；沒有來源的數字不顯示在投影片上，只在講者備註中標示 FLAG。

## 6. 已刪除的中間檔（2026-12-15，經擁有者同意）
- `animation/frames/`（約 2.0 GB 算圖影格）：重新輸出影片需完整重跑 `animation\render.ps1`（約 20 分鐘），`-EncodeOnly` 已無法直接使用。
- `demo/model/work/`（約 1.5 GB：虛擬環境、DeepPCB 資料、訓練紀錄）：重新訓練需依 `demo/model/MODEL_CARD.md` 第 9 節重建。訓練結果摘要仍保留在 `demo/model/training/`。

## 7. 藍圖流水線模式（預設）
整份簡報是一條以工程藍圖畫成的流水線（等角插畫、深藍格線底、白色線稿），輸送帶上的板子一直在流動：
- 起點顯示標題；按 →，鏡頭沿線開到下一站停下，該站機台**彈出簡報卡**（黃色虛線連回機台）。
- 同一站內再按 → 只換卡片內容；講完該站，卡片收回機台，鏡頭開往下一站。
- 站點：起點（標題）→ 1 進料（A 開場 2–4）→ 2 AOI 檢查（B 問題 5–8）→ 3 AI 檢測站（C 解決方案 9–12，到站時環形燈會亮一下）→ 4 人工複檢（D 效益 13–20）→ 5 品管關卡（A 結論 21–22）→ 終點出貨（Thank you）。
- 每張簡報卡畫成一張藍圖圖紙：格線底、雙線圖框、上緣刻度，底部是圖紙的「標題欄」（站名、頁名、講者、第幾張）；卡片打開時，場景裡的站名牌會淡出，改由標題欄顯示。
- 換頁：同一站內是舊頁滑出、新頁滑入各一次（2026-12-16 修正原本會閃兩下的問題）。
- 底部黃色進度點顯示目前在第幾站。動畫頁按 Enter 播放，Demo 頁按 2 再 Enter 辨識。
- 程式：`presentation/js/line.js`（藍圖場景與鏡頭）、`presentation/css/line.css`、`presentation/css/dark.css`（卡片內深色配色）、`presentation/js/deck.js`（站點對應 `STATION_OF`）。
- 簡報卡是投影片的 80%，文字會比全螢幕小一點；若教室投影太小，網址加 `?classic` 回到一般全螢幕投影片。PDF 備份與講者視窗一律是一般白底投影片。
- 實際播放預覽：`output/line_preview.mp4`（1 分 04 秒）；各站截圖在 `output/line_stills/`。
- 早先的方向 Demo 在 `output/prototype/`。
