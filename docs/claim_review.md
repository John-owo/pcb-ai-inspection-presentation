# Claim review — AI-Powered PCB Visual Inspection

Fact-check date: 2026-12-15 (presentation day). Source IDs refer to `docs/sources.md`.
Script sentences are copied verbatim from Appendix A of `sources/PCB_AI_Inspection_CC_Handoff_v3.md` (including original grammar). The scripts themselves were not changed. Every recommended change needs approval from the speaker concerned.

Verdict scale: **Verified** (source says the same thing) · **Partly supported** (source supports a weaker or differently defined version) · **Unverified** (no source found) · **Contradicted** (sources say otherwise).

---

## Claim 1 — Siemens Rastatt (Speaker D; reference PDF pages 3–4)

| Speaker | Script sentence (verbatim) | Verdict | What sources actually say | Recommended action | Source IDs |
|---|---|---|---|---|---|
| D | "Siemens, a company in Germany, added AI to four PCB assembly lines." | Verified, with a precision issue | Siemens Rastatt (a Siemens AG plant in Rastatt, Germany, making heating/climate-control products) integrated Siemens' own Opcenter Intelligence **AOI False Call Reduction** software into its **four production lines**, each of which has an AOI machine for PCB assemblies. The AI does not replace the AOI camera: it uses AOI measurement data plus operator classifications to decide whether an AOI-flagged board is a false call before an operator checks it. AI supplier = Siemens Digital Industries Software (same company). | Keep. Optional reword for accuracy: "Siemens' Rastatt plant in Germany added AI false-call checking to the AOI machines on four PCB assembly lines." Mention that it is Siemens' own case study. | S1, S2, S3 |
| D | "The team spent 60 percent less time reviewing inspection results." | Verified (paraphrase) | Case-study Results list: "Reduced manual inspection analysis time by 60 percent". No baseline hours, measurement period or method given. PDF p.3 caption "less time spent reviewing inspection results by hand" is a fair paraphrase. | Keep spoken line. On slide prefer the source wording: "60% less manual inspection analysis time (reported by Siemens)". | S1 |
| D | "The factory also saved about 160,000 euros in the first year." | Verified (vendor-reported) | Results list: "Achieved first-year savings of €160,287". The page does not say what the savings consist of or which calendar year. €160,287 is savings (not revenue, not investment cost). "About 160,000 euros" is a correct rounding. | Keep, with qualifier "reported by Siemens". Do not apply the figure to our factory. | S1 |
| D | "It took only eight months to earn back the investment." | Verified (vendor-reported) | Results list: "Realized ROI after eight months"; blog subtitle: ROI "in just eight months". The investment amount is not disclosed. | Keep, with qualifier "reported by Siemens". | S1, S2 |
| D / PDF p.3 | Photo caption "Figures and photograph from the Siemens Rastatt case study" | Verified (origin); licence not granted | The monitor photo on PDF p.3 is the third image on the Siemens case-study page (file `siemens-rastatt-85369-feature(2)-640x360.jpg`). No credit line or licence on the page. Siemens website terms reportedly restrict reproduction without written permission (exact clause not confirmed — see S18). | Keep for the in-class talk with a visible credit + URL. Do not post/share the deck publicly with this photo unless permission is obtained or the photo is replaced. | S1, S18 |

**Scope notes for Speaker D**
- Publication date of the case study page is not shown. The earliest dated Siemens publication of the case is the blog of 2023-08-14 [S2]; the blog has the 42% FPY and eight-month ROI but **not** the 60% or €160,287 figures, which appear only on the case-study page [S1].
- Other figures on the same page that D could use: baseline first pass yield 60%; of the 40% flagged boards, 97.5% were false calls; first pass yield "increased by 42 percent" (not stated whether relative or percentage points); 12 weeks from first discussions to commissioning.
- This is a **vendor self-report** (Siemens software at a Siemens plant). Not independent, and not proof that our factory will get the same result.
- Technical coherence: the Rastatt AI works on top of existing AOI results. That matches the handoff's pilot architecture ("existing AOI alerts → AI-assisted assessment → human review"), but it is **not** the same as Speaker C's "camera takes a picture → AI decides" description. D should not say Siemens' system is the same as ours.

---

## Claim 2 — Taiwan minimum wage (Speaker B)

| Speaker | Script sentence (verbatim) | Verdict | What sources actually say | Recommended action | Source IDs |
|---|---|---|---|---|---|
| B | "With Taiwan's minimum wage reaching 196 NTD per hour in 2026, paying staff to verify products over and over significantly drives up operating costs." | Verified (number); the cost conclusion is the speaker's argument | Ministry of Labor: from 2026-01-01 the minimum wage is **NT$196 per hour** and **NT$29,500 per month** (up from NT$190 / NT$28,590, +3.18%), under the Minimum Wage Act. It covers pay for normal working hours only, excluding overtime and holiday premiums; employer insurance/pension costs are separate, so it is a **statutory floor, not total labour cost**. Note: the Ministry has already announced **NT$205/hour and NT$30,900/month from 2027-01-01** — two weeks after the talk. | Keep. Optional add: "…and rising to 205 NTD in 2027." On slide: "NT$196/hour — statutory minimum wage, 2026 (Ministry of Labor)". Do not present it as the actual cost of an inspector. | S5, S6, S7, S8 |

---

## Claim 3 — Fatigue "after two hours" (Speaker B)

| Speaker | Script sentence (verbatim) | Verdict | What sources actually say | Recommended action | Source IDs |
|---|---|---|---|---|---|
| B | "After just two hours of continuous inspection, concentration drops sharply, leading to inconsistent judgment and missed micro-defects like hairline cracks or cold solder joints." | Unverified as stated (the "two hours" figure); the literature points to a much **earlier** decline | No source found for a two-hour threshold. Sandia review (See, 2012): in vigilance studies the performance decline is typically complete 20–35 minutes into a session, with half the loss in the first 15 minutes; Drury & Fox (1975): detection could drop up to 40% in 30 minutes; rubber-seal inspectors: 27% fewer hits in the second 15 minutes; field studies: 13–45% decrement with time on task. The standard recommendation is no more than **30 minutes** of inspection at a time. These are general inspection studies, not PCB-specific; the effect depends on task design. | Reword (speaker approval needed). Suggested: "Studies show inspectors' attention can drop within the first 30 minutes of continuous inspection, so defects are more easily missed." Do not display "2 hours". | S9 |

---

## Claim 4 — "Around 80% accuracy" (Speaker B)

| Speaker | Script sentence (verbatim) | Verdict | What sources actually say | Recommended action | Source IDs |
|---|---|---|---|---|---|
| B | "According to electronics manufacturing benchmarks, manual inspection only achieves around 80% accuracy, …" | Partly supported (different metric and wrong attribution) | No "electronics manufacturing benchmark" of 80% accuracy was found. The Sandia review says error rates of **20%–30% are frequently quoted** in the inspection literature across many task types (Drury & Fox, 1975), i.e. inspectors miss roughly 1 in 5 to 1 in 3 defects. Specific to solder: detection of soldering defects 45%–100% (Jacobson, 1952); individual inspectors detected 43%–100% of solder defects (McCornack, 1961). These are **defect-detection (miss) rates**, not overall "accuracy", and the studies are old and not PCB-assembly benchmarks. A Siemens blog claims a 30% chance an operator misses a real error but cites no source. | Reword (speaker approval needed). Suggested: "Inspection studies often report that human inspectors miss 20 to 30 percent of defects." Remove "electronics manufacturing benchmarks". Show only with qualifier and citation. | S9 (S4 vendor, unsourced) |

---

## Claim 5 — AOI false calls "exceeding 30%" (Speaker B)

| Speaker | Script sentence (verbatim) | Verdict | What sources actually say | Recommended action | Source IDs |
|---|---|---|---|---|---|
| B | "… while traditional AOI often generates false-call rates exceeding 30%." | Partly supported (one vendor-reported plant; not an industry rate) | No independent industry-wide false-call rate was found. Best concrete figure: at Siemens Rastatt **before** AI, first pass yield was 60% and 97.5% of the 40% flagged boards were false calls — i.e. about **39% of all boards** were good boards flagged by AOI (our arithmetic from S1). A Siemens blog says "up to 95%" of AOI **alarms** are false calls (unsourced; different denominator: share of alarms, not share of boards). An academic Siemens dataset shows ~99% label imbalance but reports no false-call rate. Rates depend heavily on AOI programming, product and definition. | Reword (speaker approval needed). Suggested: "At one Siemens plant, about 39 percent of boards were flagged by AOI even though they were good." or qualitative: "AOI can flag many good boards as defective." Do not display ">30%" as an industry figure. | S1, S4, S10 |
| B | "Even slight lighting shifts, surface reflections, or tiny component tolerances trigger massive false alarms—a problem known in the industry as 'overkill.'" | Partly supported (not separately researched) | Siemens materials describe AOI false calls caused by variation (search snippet of a Siemens white paper mentioned dust, scratches, lighting; not read in full). "Overkill" as industry term was not checked. | Keep as qualitative; no on-slide number. | S1, S3 |

---

## Claim 6 — Technical consistency (Speaker C)

| Speaker | Script sentence (verbatim) | Verdict | What sources actually say | Recommended action | Source IDs |
|---|---|---|---|---|---|
| C | "Unlike traditional AOI, our AI model learns from a large number of PCB images." | Partly supported | Fair contrast with **rule-based** AOI programs. But modern AOI vendors already ship AI/learning features (e.g. Koh Young's AI programming and incrementally learning review models), and the Siemens Rastatt AI learns from AOI measurement data and operator decisions, not only images. | Reword lightly: "Unlike rule-based AOI programs, our AI model learns from many labelled PCB images." | S3, S12, S1 |
| C | "It can identify different types of defects, such as missing components, incorrect component positions, and soldering defects." | Unverified for our demo — depends on training data | Common public datasets (DeepPCB; Huang & Wei 2019) contain **bare-board copper defects** (open, short, mousebite, spur, pin hole, spurious copper), not missing components, placement or solder joints. A model trained on them cannot show those defect types. Visible-light cameras cannot see hidden joints such as BGA solder balls; those need X-ray (AXI). | Make the list match the demo model's real classes (speaker approval needed). Add if useful: "Hidden joints like BGAs still need X-ray inspection." | S16, S17, S13 |
| C | "Our AI model automatically detects defects and marks their locations on the image." | Depends on demo | Must match real inference; if the demo is simulated it must be labelled as such (handoff §7). DeepPCB's 98.6% mAP is a lab benchmark, not factory performance. | Keep only if real inference runs; otherwise "Illustrative demo — simulated results". | S16 |

**Resolved 2026-12-16 (C's own decision, Part C rewritten):** the talk no longer claims anything about our
trained model. The AI is presented as a double-check of AOI alarms; the three defect types (missing part,
shifted part, solder bridge) are shown on our own rendered board in a concept inspection screen that is
labelled "Concept demo · simulated results" and "No AI model is running here". The DeepPCB model is kept
outside the talk (demo/model, presentation/yolo_demo_legacy.html). The "Unlike traditional AOI" sentence was
dropped: the new script says the AI double-checks the AOI's alarms, which also matches how the Siemens
Rastatt system works (S1). Not shown on slides: hidden joints such as BGAs still need X-ray (S13), a fair
answer if asked.

---

## Claim 7 — Background (Speaker A)

| Speaker | Script sentence (verbatim) | Verdict | What sources actually say | Recommended action | Source IDs |
|---|---|---|---|---|---|
| A | "In electronics manufacturing, PCBs are getting smaller in size and more complex in structure every year." | Partly supported (qualitative trend; "every year" not quantified) | Trade source: ultra-HDI boards reach line/space below 25 µm and microvias below 30 µm, where traditional inspection tools become insufficient. No annual statistic found. | Keep as general background; no number on slide. | S14 |

---

## Claim 8 — Other on-slide items checked

| Speaker | Item | Verdict | Note | Source IDs |
|---|---|---|---|---|
| D | "AI can still make mistakes. For example, changes in lighting or product design can affect its performance." | Supported | Siemens-affiliated study: false-call model performance "decays immediately" on later production data, with slip rates above target — models need monitoring and retraining. | S10 |
| A / D | Pilot metrics (miss rate, false alarm rate, inspection time) | Supported as good practice | S10 defines "volume reduction" (good boards removed from manual review) and "slip rate" (defective boards passed) as the business metrics for false-call reduction; IPC-A-610J is the current acceptance standard for judging defects. | S10, S15 |

---

## Items needing speaker approval

1. **B — "two hours" fatigue figure.** No source; studies show attention can drop within 20–35 minutes. Approve reword to "within the first 30 minutes" or a qualitative statement.
   - 中文：「兩小時後專注力下降」查無來源，文獻顯示約 20–35 分鐘內就會下降，請 B 同意改寫。
2. **B — "around 80% accuracy… electronics manufacturing benchmarks".** Literature says inspectors often miss 20–30% of defects (general inspection, not an electronics benchmark). Approve reword and removal of "benchmarks".
   - 中文：「人工檢測約 80% 準確率」非電子業基準，文獻是「常漏檢 20–30% 缺陷」，請 B 同意改寫。
3. **B — "false-call rates exceeding 30%".** Not an industry figure; one Siemens plant had about 39% of boards falsely flagged. Approve reword to the Siemens example or a qualitative phrase.
   - 中文：「AOI 誤判率超過 30%」無業界通用數據，僅 Siemens 單一工廠約 39%，請 B 同意改寫。
4. **B — minimum wage (optional).** 196 NTD is correct for 2026; consider adding that it rises to 205 NTD on 2027-01-01 and that it is a legal minimum, not total labour cost.
   - 中文：196 元正確；可補充 2027 年起 205 元，且只是法定最低工資、非雇主總成本。
5. **C — defect types listed.** ✔ Resolved 2026-12-16: Part C now shows them in a labelled concept demo on our rendered board, not as model results.
   - 中文：已解決（2026-12-16）：C 改用標明「概念展示、模擬結果」的檢測畫面呈現，不再宣稱是模型結果。
6. **C — "Unlike traditional AOI".** ✔ Resolved 2026-12-16: sentence removed; the AI is presented as a double-check of AOI alarms.
   - 中文：已解決：刪除此句，改為 AI 複核 AOI 警報。
7. **D — Siemens figures.** All four numbers are correct as reported by Siemens; say "Siemens reported…" and avoid implying our factory will get the same. Optionally say the AI checks AOI alarms rather than replacing AOI.
   - 中文：Siemens 數字皆正確但屬廠商自述，請加「Siemens 表示」並勿套用到我們工廠。
8. **D / deck owner — Siemens photo (PDF p.3).** Photo is from the Siemens case-study page with no licence; keep a visible credit for class use and do not share the deck publicly with it without permission.
   - 中文：PDF 第 3 頁照片來自 Siemens 案例頁，未標授權；課堂使用請標註出處，勿公開散布。

---

## Recommended on-slide wording

- **Siemens (D):** "Siemens Rastatt, Germany — AI false-call checking on 4 AOI-equipped PCB lines"
- "−60% manual inspection analysis time*" · "€160,287 first-year savings*" · "ROI after 8 months*"
- Footnote: "*Reported by Siemens (vendor case study, Siemens Rastatt). Not independently verified; results vary by factory."
- Photo credit: "Photo: Siemens Digital Industries Software, Siemens Rastatt case study (resources.sw.siemens.com)"
- **Wage (B):** "NT$196/hour — statutory minimum wage, Taiwan 2026 (Ministry of Labor)"; optional "NT$205 from Jan 2027"
- **Fatigue (B):** "Attention can drop within 30 minutes of continuous inspection (Sandia review, See 2012)"
- **Human accuracy (B):** "Inspection studies: humans often miss 20–30% of defects (See 2012)"
- **False calls (B):** "One Siemens plant: ~39% of boards flagged by AOI were actually good (Siemens case study)" — or qualitative only: "Many AOI alarms are false calls"
- **AI (C):** "Learns from labelled PCB images — unlike rule-based AOI programs"
- **Limits (C/D):** "Hidden joints (e.g. BGA) still need X-ray" · "AI models drift — keep human review during the pilot"
- **Demo (C):** used on slide 11: "Concept demo · simulated results" and "No AI model is running here"
