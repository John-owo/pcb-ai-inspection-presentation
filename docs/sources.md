# Source log — AI-Powered PCB Visual Inspection

All sources accessed 2026-12-15. Figures below were read on the source page itself (not taken from search-engine summaries) unless the entry says otherwise. Quotations are short phrases only. "Vendor" marks material published by a company that sells the product it describes.

---

## A. Siemens Rastatt case (Speaker D, reference PDF pages 3–4)

### [S1] Using AOI false call reduction software increases first pass yield by 42 percent (Siemens Rastatt case study)
- **Publisher:** Siemens Digital Industries Software (web case study; customer = Siemens Rastatt, a Siemens AG plant in Rastatt, Germany)
- **Date:** No publication date on the page. Earliest dated Siemens publication of this case is [S2] (2023-08-14). The AOI screen in the case-study photo shows a date reading 28 June 2023 (our observation of the image, not a stated date).
- **URL:** https://resources.sw.siemens.com/en-US/case-study-siemens-rastatt
- **Supports:**
  - "Results" list on the page: "Reduced manual inspection analysis time by 60 percent"; "Achieved first-year savings of €160,287"; "Realized ROI after eight months"; "Increased first pass yield by 42 percent"; first discussions to commissioning in 12 weeks.
  - Scope: four production lines, each with an AOI machine for PCB assemblies; Opcenter Intelligence AOI False Call Reduction (AOI FCR) integrated across all four lines.
  - Baseline: first pass yield was 60 percent, and 97.5 percent of the remaining 40 percent were false calls (our arithmetic: about 39% of all inspected boards were good boards flagged by AOI).
  - How it works: an AI model is built from AOI measurement data plus operator-classified results; it runs on Siemens Industrial Edge devices and decides whether an AOI-flagged board is a false call before an operator checks it. It does not replace the AOI machine.
  - AI supplier: Siemens Digital Industries Software itself (Opcenter Intelligence / AOI FCR, SaaS, part of Siemens Xcelerator). No third-party AI vendor is named.
  - Plant products: heating and climate-control products (controls, valves, burner systems); industry tag on page: "Electronics, Semiconductor devices".
- **Not stated:** what the €160,287 is made of; what the investment cost was; the year of measurement; whether "42 percent" is relative or percentage points; how the 60% time reduction was measured.
- **Images on the page (no caption credit, no licence, no "©" line shown on the page):**
  1. Header image — alt text repeats the title. File: `siemens-rastatt-85369-shero-2560x1440.jpg` on images.sw.cdn.siemens.com.
  2. Dashboard screenshot — alt text: dark dashboard with coloured table, pie chart and bar chart. File: `siemens-rastatt-85369-feature(1)-640x360.jpg`.
  3. **Monitor photograph** — alt text: monitor showing software windows with circuit-board imagery. File: `https://images.sw.cdn.siemens.com/siemens-disw-assets/public/6SUK4TXCidUZjsKvQA5yZJ/en-US/siemens-rastatt-85369-feature(2)-640x360.jpg`. **This is the same photograph used on page 3 of `sources/PCB-Inspection-Visual-v2.pdf`** (visually compared: same HP monitor, same AOI review screen layout).
- **Reliability:** Vendor self-reported marketing case study (Siemens selling a Siemens product to a Siemens plant). Useful as one real example; not independent evidence; not generalisable to other factories.

### [S2] Siemens Rastatt increases first pass yield by 42 percent with AOI false call reduction software
- **Author/publisher:** Shirley Segev, Siemens Digital Industries Software, Opcenter blog
- **Date:** 2023-08-14
- **URL:** https://blogs.sw.siemens.com/opcenter/siemens-rastatt-increases-first-pass-yield-by-42-percent-with-aoi-false-call-reduction-software/
- **Supports:** Dates the case; four production lines with AOI; subtitle says Siemens Rastatt achieved ROI "in just eight months"; 42% FPY improvement; under 12 weeks to commissioning; quote from Tobias Morlock (head of process and technology, manufacturing, Siemens Rastatt) that an operator must check every AOI-flagged board manually; mentions "alarm fatigue". Links to [S1].
- **Does not contain:** the €160,287 figure or the 60% time figure (those appear only in [S1]).
- **Reliability:** Vendor blog.

### [S3] AOI machine false call reduction (product page, Opcenter Intelligence AOI FCR)
- **Publisher:** Siemens
- **Date:** undated product page
- **URL:** https://www.siemens.com/en-us/products/opcenter/manufacturing-intelligence/aoi-fcr/ (redirect target of https://plm.sw.siemens.com/en-US/opcenter/manufacturing-intelligence/aoi-fcr)
- **Supports:** The product "uses AI to predict whether a failed PCB is a false call or a real error"; it re-evaluates AOI results before the human operator; trained on AOI data plus manual inspection findings. Shows that AI here is an add-on layer after AOI, not a replacement camera system.
- **Reliability:** Vendor marketing; no figures on this page.

### [S4] When automated processes actually slow down production
- **Author/publisher:** Tova Levy, Siemens Digital Industries Software, Opcenter blog
- **Date:** 2023-10-23
- **URL:** https://blogs.sw.siemens.com/opcenter/when-automated-processes-actually-slow-down-production/
- **Supports:** Claims "up to 95%" of AOI alarms are false calls; claims manual inspection has a 30 percent chance of missing a real error. **Neither figure has a cited source.**
- **Reliability:** Vendor blog, unsourced numbers — use only as "a vendor claims", or not at all.

---

## B. Taiwan minimum wage (Speaker B)

### [S5] 最低工資連十漲！審議會決定自115年1月1日起，每月最低工資調升至29,500元，每小時最低工資調升至196元
- **Publisher:** 勞動部 Ministry of Labor (Taiwan), press release
- **Date:** 2025-09-26
- **URL:** https://www.mol.gov.tw/1607/1632/1640/84947/
- **Supports:** From 2026-01-01 (民國115年): monthly NT$29,500 (from NT$28,590, +3.18%); hourly NT$196 (from NT$190). Legal basis: Minimum Wage Act (最低工資法). At the time of release the decision still had to be submitted to the Executive Yuan for approval.
- **Reliability:** Official government source.

### [S6] 何謂最低工資？…（Ministry of Labor FAQ）
- **Publisher:** 勞動部 Ministry of Labor
- **Date:** first published 2014-11-25; last updated 2026-04-21
- **URL:** https://www.mol.gov.tw/1607/28690/2282/2284/2290/7121/
- **Supports:** States that from 115年1月1日 the monthly minimum wage is NT$29,500 and the hourly minimum wage is NT$196 (confirms it is in force in 2026). The figures cover pay for normal working hours (正常工作時間) and exclude overtime and rest/holiday premium pay. Says nothing about employer insurance/pension contributions, so the minimum wage is **not** total employer labour cost.
- **Reliability:** Official government source.

### [S7] 最低工資連11漲！審議會決定自116年1月1日起，每月最低工資調升至30,900元，每小時最低工資調升至205元
- **Publisher:** 勞動部 Ministry of Labor, press release
- **Date:** published 2026-09-24 (updated 2026-09-29)
- **URL:** https://www.mol.gov.tw/1607/1632/1633/99195?forward=Y
- **Supports:** From 2027-01-01: monthly NT$30,900, hourly NT$205 (up from NT$29,500 / NT$196). Relevant because the talk is on 2026-12-15, two weeks before the change.
- **Reliability:** Official government source.

### [S8] 勞動部公告 116年最低工資月薪3萬900元
- **Publisher:** Central News Agency (中央社)
- **Date:** 2026-10-16 (updated 2026-10-17)
- **URL:** https://cna.com.tw/news/ahel/202610160269.aspx
- **Supports:** Ministry of Labor formally announced (公告) the 2027 rates (NT$30,900 / NT$205 from 2027-01-01); confirms 2026 rates of NT$29,500 / NT$196.
- **Reliability:** National news agency; secondary to [S7].

---

## C. Human inspection performance (Speaker B)

### [S9] Visual Inspection: A Review of the Literature (SAND2012-8590)
- **Author/publisher:** Judi E. See, Sandia National Laboratories (U.S. DOE)
- **Date:** October 2012
- **URL:** https://www.osti.gov/biblio/1055636 (full text: https://www.osti.gov/servlets/purl/1055636; DOI 10.2172/1055636)
- **Note on report number:** The report number is **SAND2012-8590**, not SAND2012-0042 as given in the brief.
- **Supports (read in the full text):**
  - Accuracy: error rates of 20% to 30% are "frequently quoted in the inspection literature" across many inspection task types (citing Drury & Fox, 1975). Table 4 lists observed defect-detection rates from 9% to 100% depending on task; Jacobson (1952), soldering-defect inspection: 45%–100%. McCornack (1961): detection of solder defects by individual inspectors ranged from 43% to 100%.
  - Vigilance: decline in performance "is typically complete 20 to 35 minutes" into a session, with at least half of the loss in the first 15 minutes (Teichner, 1974, lab vigilance tasks). Drury & Fox (1975): detection could deteriorate up to 40% in 30 minutes. Fox (1977), rubber-seal inspectors: 27% drop in hits from the first to the second 15-minute period. Field studies (Drury & Watson, 2002): 13%–45% decrement in hits with time on task. Ghylin et al. (2007): X-ray security screeners over four hours, detections dropped from Hour 1 to Hour 4.
  - Recommendation: inspectors spend no more than 30 minutes at a time inspecting (several sources cited).
  - No "two hours" threshold and no "80% accuracy" figure appears in the review.
  - Public release: "Approved for public release; further dissemination unlimited."
- **Reliability:** High — U.S. national laboratory literature review, but much of the evidence is older and not specific to PCB assembly.

---

## D. AOI false calls and AI false-call reduction (Speakers B, C, D)

### [S10] Towards Improved Research Methodologies for Industrial AI: A case study of false call reduction
- **Authors:** Korbinian Pfab, Marcel Rothering (Siemens AG, Erlangen; Pfab also University of Helsinki)
- **Date:** arXiv 2025-06-17 (arXiv:2506.14521); listed as accepted to IEEE COMPSAC 2025
- **URL:** https://arxiv.org/abs/2506.14521 (HTML: https://arxiv.org/html/2506.14521v1)
- **Supports:** Defines the useful pilot metrics: "volume reduction" (share of good boards removed from manual review) and "slip rate" (defective boards wrongly passed). Business targets in the paper were ≥40% volume reduction with ≤1% slip. The models' performance "decays immediately" on later time slices, with slip rates above target — evidence that AI models drift and must be monitored (supports Speaker D's "AI can still make mistakes"). Dataset labels have an extreme class imbalance (about 99%), but the paper does not report an overall AOI false-call rate.
- **Reliability:** Preprint by Siemens-affiliated researchers; peer-reviewed conference acceptance stated on arXiv listing. Good for metrics and caveats, not for a headline false-call rate.

### [S11] A Machine Learning Based Approach to Detect False Calls in SMT Manufacturing
- **Authors:** N. Thielen, D. Werner, K. Schmidt, R. Seidel, A. Reinhardt, J. Franke (FAU Erlangen-Nürnberg)
- **Venue/date:** 43rd International Spring Seminar on Electronics Technology (ISSE 2020)
- **DOI:** 10.1109/ISSE49702.2020.9121044 — listing: https://cris.fau.de/publications/247683995
- **Supports:** Academic (non-vendor) work on using ML trained on AOI measurement data to identify false calls that otherwise need manual verification; kNN best on small data sets, ANN / random forest better on large ones.
- **Reliability:** Peer-reviewed conference paper; only the abstract/listing was read, full text not checked. No false-call rate figure taken from it.

### [S12] AI-Powered AOI: The Key to Higher Yields and Smarter Factories
- **Publisher:** Koh Young (AOI equipment maker)
- **Date:** undated
- **URL:** https://kohyoung.com/en/?p=17980
- **Supports:** That modern commercial AOI already includes AI features — e.g. AI-recommended AOI programming (KAP), AI anomaly detection on SPI/AOI data (KPO), and Smart Review "continuously refining defect detection models through incremental learning". Use to qualify "Unlike traditional AOI…".
- **Reliability:** Vendor marketing; use only for "vendors now offer AI features", not for performance numbers (e.g. its "up to 70%" programming-time claim).

---

## E. Hidden joints / X-ray (Speaker C)

### [S13] Knocking Down the Bone Pile: X-ray Inspection of Ball Grid Array Solder Joints
- **Author/publisher:** Nash Bell, I-Connect007 (SMT007 Magazine, July 2026 issue)
- **Date:** 2026-08-07 (online)
- **URL:** https://iconnect007.com/article/151020/knocking-down-the-bone-pile-xray-inspection-of-ball-grid-array-solder-joints/151017/smt
- **Supports:** BGA solder connections are "hidden beneath the device"; optical microscopes/endoscopes are limited for voiding and solder bridging; X-ray is used to inspect internal BGA joints. Supports: a visible-light camera cannot verify hidden joints; X-ray (AXI) is needed.
- **Reliability:** Industry trade magazine article; author affiliation not stated.

---

## F. Background (Speaker A)

### [S14] UHDI Fundamentals: UHDI Technology and Automated Inspection
- **Author/publisher:** Anaya Vardya (American Standard Circuits), I-Connect007 (Design007 Magazine, October 2025)
- **Date:** 2025-11-03 (online)
- **URL:** https://iconnect007.com/article/147548/uhdi-fundamentals-uhdi-technology-and-automated-inspection/147545/smt
- **Supports:** Ultra-HDI boards now reach line/space below 25 µm and microvias below 30 µm; at these sizes "traditional inspection tools and practices become insufficient". Supports "PCBs are getting smaller and more complex" (for bare-board fabrication).
- **Reliability:** Trade magazine column by a PCB-fabricator executive; qualitative, not a market statistic.

### [S15] IPC Releases "J" Revisions to Two Leading Standards for Electronics Assembly
- **Publisher:** IPC (Association Connecting Electronics Industries), news release
- **Date:** 2024-04-08
- **URL:** https://www.electronics.org/news-release/ipc-releases-j-revisions-two-leading-standards-electronics-assembly
- **Supports:** IPC-A-610J (post-assembly acceptance standard) and IPC J-STD-001J (soldering requirements) are the current reference standards. Useful as "defects judged against IPC-A-610 criteria" in the pilot design.
- **Reliability:** Standards body, primary source. (The standards themselves are paid documents and were not read.)

---

## G. Datasets for C's demo (Speaker C)

### [S16] Online PCB Defect Detector On A New PCB Defect Dataset (DeepPCB)
- **Authors:** Sanli Tang, Fan He, Xiaolin Huang, Jie Yang (Shanghai Jiao Tong University)
- **Date:** arXiv 2019-02-17 (arXiv:1902.06197)
- **URL:** https://arxiv.org/abs/1902.06197 ; dataset: https://github.com/tangsanli5201/DeepPCB
- **Supports:** 1,500 template/test image pairs, six defect types: open, short, mousebite, spur, pin hole, spurious copper; images from a linear-scan CCD (~48 px/mm); reported 98.6% mAP at 62 FPS on this dataset.
- **Important limit:** these are copper-pattern (bare-board) defects. DeepPCB does **not** cover missing components, wrong placement or solder-joint defects that Speaker C lists.
- **Licence:** GitHub sidebar says MIT, but the README says the dataset is for research purposes only — treat as research/educational use only.
- **Reliability:** Widely cited academic dataset; 98.6% is a lab benchmark, not factory performance.

### [S17] A PCB Dataset for Defects Detection and Classification (often called PKU-Market-PCB)
- **Authors:** Weibo Huang, Peng Wei
- **Date:** arXiv 2019-01-24 (arXiv:1901.08204)
- **URL:** https://arxiv.org/abs/1901.08204
- **Supports:** 1,386 synthesized images with six defect types for detection/classification/registration. The arXiv page does not list the lab affiliation, so the "PKU" attribution is not confirmed here.
- **Reliability:** Academic dataset; synthesized defects; bare-board type defects.

---

## H. Image rights

### [S18] Siemens Terms of Use (website)
- **Publisher:** Siemens AG
- **URL:** https://www.siemens.com/en-us/terms-of-use/
- **Status: partly unverified.** A search-engine excerpt of the Siemens Terms of Use said website content may not be copied or reproduced without prior written permission; two direct fetches of the page did not return the text of Section A, so the exact clause was not confirmed by us.
- **Image-credit finding:** The Rastatt monitor photo ([S1], image 3) shows **no credit line, caption credit or licence** on the case-study page. Treat it as © Siemens. For an in-class presentation, show a visible credit ("Photo: Siemens Digital Industries Software, Siemens Rastatt case study", plus URL). Do not publish or redistribute the deck with this photo online without permission; replace with an own photo or a clearly labelled illustration if the deck will be shared outside class.

---

## I. Added by the deck builder

### [S19] List of electronic component packaging types — "Rectangular passive components"
- **Publisher:** Wikipedia (accessed 2026-12-15)
- **URL:** https://en.wikipedia.org/wiki/List_of_electronic_component_packaging_types
- **Supports:** Approximate length × width of chip components: 0805 = 2.0 × 1.25 mm; 0603 = 1.6 × 0.8 mm; 0402 = 1.0 × 0.5 mm; 0201 = 0.6 × 0.3 mm; 01005 = 0.4 × 0.2 mm (imperial codes). Used for the to-scale drawing on slide 3.
- **Reliability:** Tertiary/encyclopedic; values are the standard nominal case sizes. Good enough for an illustrative to-scale drawing.
