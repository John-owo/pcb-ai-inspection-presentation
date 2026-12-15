# Speaker notes by slide

Script text is copied verbatim from the group drafts (Appendix A of the handoff) and split by slide; nothing rewritten.
`[cue]` lines are operator cues, `FLAG` lines point to items needing the speaker's approval (see claim_review.md).
In the deck these notes are visible only in the presenter window (press **P**).

## 1. Opening — a tiny defect — Speaker A (~0:11)
- *[A · Monkey] [slide appears — pause, let the image land]*

> Please Imagine this scene: a tiny solder defect on a PCB and past inspection.


## 2. One tiny defect, real consequences — Speaker A (~0:22)
> It gets assembled into a finished product and shipped to a customer. A few days later, the product fails.

- *[click → consequences appear]*

> Suddenly, your factor is dealing with customer complaints, costly compensation, and damaged business trust—all cost because of one missed tiny defect.


## 3. Background — smaller, more complex boards — Speaker A (~0:33)
> In electronics manufacturing, PCBs are getting smaller in size and more complex in structure every year.

> As quality management supervisors, you face a tough challenge every day: how to maintain high product quality under tight time pressure.

> Right now, most factories rely on manual inspection or traditional automated optical inspection. While these methods used to be very helpful, they are starting to struggle with today’s products.


## 4. Objective & overview — Speaker A (~0:25)
> Our goal today is to show why your factory should introduce an AI-powered visual inspection system on one production line first.

> First, we’ll examine the limitations of current inspection methods. Next, we’ll explain our AI solution and how it works. Finally, we’ll look at the system’s value, costs, and overall feasibility.

- *[hand over to B]*


## 5. Current inspection process — Speaker B (~0:20)
> Currently, our PCB production line relies on a combination of traditional Automated Optical Inspection (AOI) and manual visual checks. While this setup worked in the past, it has become a major bottleneck for our quality control and profit margins.


## 6. Why AOI gives false alarms — Speaker B (~0:20)
> First, traditional AOI lacks flexibility. Because it operates on rigid, rule-based algorithms, it cannot adapt to minor variations.

> Even slight lighting shifts, surface reflections, or tiny component tolerances trigger massive false alarms—a problem known in the industry as "overkill."


## 7. The cost of repeated checks — Speaker B (~0:34)
> Second, to double-check these false alarms, we depend heavily on human operators. With Taiwan’s minimum wage reaching 196 NTD per hour in 2026, paying staff to verify products over and over significantly drives up operating costs.

- *[gesture to the curve]*

> More critically, human vision suffers from rapid fatigue. After just two hours of continuous inspection, concentration drops sharply, leading to inconsistent judgment and missed micro-defects like hairline cracks or cold solder joints.

- **FLAG for B: “after just two hours” — see docs/claim_review.md. The slide shows only a qualitative, illustrative curve.**


## 8. When defects escape — Speaker B (~0:37)
> According to electronics manufacturing benchmarks, manual inspection only achieves around 80% accuracy, while traditional AOI often generates false-call rates exceeding 30%.

- **FLAG for B: the 80% / 30% figures are not shown on the slide until a source is confirmed — see docs/claim_review.md.**

> When defective PCBs slip past our line and reach customers, the financial impact is severe—resulting in expensive rework, high material scrap rates, warranty claims, and damaged brand reputation.

- *[click → question appears]*

> Clearly, continuing with these outdated methods is no longer sustainable. So, how can we break this cycle of high costs and inspection errors?

- *[hand over to C · John]*


## 9. Our solution — Speaker C (~0:18)
> To solve these problems, we propose an AI-powered visual inspection system.

> Our system combines industrial cameras, artificial intelligence, and automation to automatically detect defects on PCBs.

> Now, let me show you how our system works.

- *[→ next slide: animation]*


## 10. How it works — 3D workflow animation — Speaker C (~0:41)
- *[demo cue] Press ENTER (or click) to start the animation. Enter again = pause/resume · R = restart · → after it ends = next slide.*

- *[animation 0–7 s · board enters on conveyor]*

> First, the PCB enters the inspection system through a conveyor belt.

- *[7–15 s · camera + ring light capture]*

> Next, an industrial camera takes a picture of the PCB.

- *[15–24 s · AI analysis on the interface]*

> Then, our AI model analyzes the image and checks for defects.

- *[24–35 s · pass vs. manual review]*

> Finally, if no defects are detected, the PCB moves to the next stage. Otherwise, it is sent to a separate area for further inspection.

- Concept animation of the proposed pilot — not real machine footage. Fallback: animation/output/storyboard.jpg or the MP4 in media/video.


## 11. AI defect detection — Speaker C (~0:20)
> The key part of our system is artificial intelligence.

> Unlike traditional AOI, our AI model learns from a large number of PCB images.

> It can identify different types of defects, such as missing components, incorrect component positions, and soldering defects.

- **FLAG for C (John): our classroom model is trained on bare-board defects (DeepPCB), not on these assembly defects — see docs/claim_review.md for suggested wording.**


## 12. Live demonstration — Speaker C (~0:55)
- *[demo cue] Keys: 1–4 choose a board · ENTER run · C clear · → next slide (when results are shown).*

- *Suggested run: 2 (defective board) → Enter; then 1 (its defect-free template) → Enter.*

> Now, let's take a look at a real demonstration.

> Here, we have an image of a PCB.

> Our AI model automatically detects defects and marks their locations on the image.

> As you can see, we can easily identify where the problems are.

- **Mode badge shows LIVE (real in-browser inference) or RECORDED (real outputs of the same model, saved earlier). Say which one if asked.**

- *[transition to D]*

> Now that we know how the system works, let's move on to the benefits it can bring to our company.


## 13. Imagine you’re checking a board (PDF p1) — Speaker D (~0:15)
> So, can AI help us save time and improve quality?

> People can make mistakes when they are tired.

> Traditional AOI is fast and consistent, but sometimes it gives false alarms.


## 14. AI can double-check those alerts (PDF p2) — Speaker D (~0:12)
> AI can help reduce these false alarms.

> This means workers can spend less time checking good boards and focus more on real problems.


## 15. How much time can AI save? (PDF p3) — Speaker D (~0:14)
> Let’s look at a real example.

> Siemens, a company in Germany, added AI to four PCB assembly lines.

> The team spent 60 percent less time reviewing inspection results.


## 16. What did Siemens save in the first year? (PDF p4) — Speaker D (~0:11)
> The factory also saved about 160,000 euros in the first year.

> It took only eight months to earn back the investment.


## 17. Would it pay off for us? (PDF p5) — Speaker D (~0:15)
> Of course, AI is not free.

> We need to pay for equipment and system setup.

> We also need to collect and label images and keep the AI system updated.


## 18. Where could we save? (PDF p6) — Speaker D (~0:12)
> However, AI may help reduce labor costs, rework, waste, and customer returns.

> We need to compare these savings with the total cost.


## 19. AI can make mistakes (PDF p7) — Speaker D (~0:13)
> AI can still make mistakes.

> For example, changes in lighting or product design can affect its performance.

> That’s why we still need human inspectors.


## 20. Start with one line (PDF p8) — Speaker D (~0:25)
> We suggest starting with one production line first.

> We can check if AI reduces false alarms and saves time and money without missing more defects.

> If the results are good, we can use it on more production lines.

- *[hand back to A · Monkey]*

> Now, I’ll hand it back to Monkey to wrap up our presentation.


## 21. To conclude — summary — Speaker A (~0:39)
> To conclude, let’s return to our main point : why is AI visual inspection worth trying?

> Remember the defective PCB we mentioned at the beginning? Through today’s presentation, we saw how manual inspection and traditional AOI can easily lead to missed defects or inconsistent results. We also see how an AI system works to help manufacturers catch defects more consistently. At the same time, even when we consider the implementation costs, value, and overall feasibility, it is still well worth evaluating.


## 22. Action request — one-line trial — Speaker A (~0:24)
> Therefore, we recommend starting with a trial on one production line and deciding whether to expand after confirming the results. Before the trial begins, we can set clear evaluation,such as miss rate, false alarm rate, and inspection time—so future decisions can be based on real data.


## 23. Thank you / Q&A — Speaker A (~0:08)
> Thank you for your time and attention. We’d be happy to take your questions

- *[Q&A — all speakers. References are on the next (appendix) slide.]*


## 24. References — Speaker —
- *Appendix for Q&A — not part of the 10-minute talk.*

