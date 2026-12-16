# Speaker notes by slide

Script text of A, B and D is copied verbatim from the group drafts (Appendix A of the handoff) and split by slide; nothing rewritten.
Part C (slides 9–12) was rewritten on 2026-12-16 at the request of its speaker, C (John), for the staged 3D walkthrough and the concept inspection screen.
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


## 9. Our solution — keep the AOI, add an AI double-check — Speaker C (~0:31)
- *[C · John] [slide appears]*

> To solve these problems, we don’t replace our AOI. We add an AI double-check right after it.

> The AI learns from pictures of our own boards.

- *[click → the two routes appear]*

> When the AOI flags a board, the AI looks at the same picture again. False alarms go back to the line. Real defects, or anything the AI isn’t sure about, go to a person.

- *[→ the line walkthrough]*


## 10. How it works on the line — 3D walkthrough — Speaker C (~0:38)
- *[3D walkthrough · → plays to the next stop (press → again to skip ahead) · ← jumps back one stop]*

> Let me show you how it works on the line.

- *[→ boards move into the AOI station]*

> Every board goes through the AOI station, and the camera takes a picture.

- *[→ the station screen, board 01]*

> Then the AI checks every AOI alarm. This board had two alarms, and both are false alarms. So it goes straight back to the line.

- *[→ board 02]*

> The next board is different. Let’s look at the screen.

- Concept animation of the proposed pilot, rendered in Blender (animation/). Offline fallback: each stop is also a still image, so the slide works even if the video cannot play.


## 11. Inspection screen — concept demo — Speaker C (~0:51)
- *[inspection screen · → next step · keys 1–6 zoom to an alarm, 0 fits the board · click Board 01 in the queue to show it]*

> This is a concept of the review screen. The results are simulated, not a live AI. The AOI flagged six areas on this board.

- *[→ the AI checks each alarm]*

> The AI checks them one by one. Two are false alarms, like this reflection on a metal part, so they’re cleared.

- *[→ evidence pictures]*

> Three are real defects: a missing part, a shifted part, and a solder bridge. And for one area, the AI isn’t sure.

- *[→ route the board]*

> So the inspector checks four areas instead of six, with the pictures ready. Every decision is saved, so we can measure the pilot.

- Scripted concept demo (animation/demo_flags.py); board images rendered in Blender from the same 3D board as the walkthrough. Not model output. If asked: our group also trained a YOLO model on DeepPCB (bare-board defects); it is kept in demo/model and presentation/yolo_demo_legacy.html, outside the talk.


## 12. Where each board goes — Speaker C (~0:34)
- *[slide opens → the camera pulls back on its own (→ skips ahead)]*

> Back on the line, the first board moves on. The second board goes to the review area, where a person makes the final call. And our QA gate at the end of the line stays on during the pilot.

- *[transition to D]*

> Now that we know how the system works, let’s move on to the benefits it can bring to our company.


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

