# Speaker notes by slide

Script text of A and B is copied verbatim from the group drafts (Appendix A of the handoff) and split by slide; nothing rewritten.
Part D (slides 13–20) was rewritten by its speaker, D, on 2026-12-16 (PR #1, with a 150-second script in docs/PCB-D-Benefits-150s.txt).
Part C (slides 9–12) was rewritten on 2026-12-16 at the request of its speaker, C (John), for the staged 3D walkthrough and the concept inspection screen.
`[cue]` lines are operator cues, `FLAG` lines point to items needing the speaker's approval (see claim_review.md).
In the deck these notes are visible only in the presenter window (press **P**).

## 1. Opening — a tiny defect — Speaker A (~0:11)
- *[A · Monkey] [slide appears — pause, let the image land]*

> Please Imagine this scene: a tiny solder defect on a PCB and past inspection.


## 2. One tiny defect, real consequences — Speaker A (~0:22)
> It gets assembled into a finished product and shipped to a customer. A few days later, the product fails.

> Suddenly, your factor is dealing with customer complaints, costly compensation, and damaged business trust—all cost because of one missed tiny defect.


## 3. Background — smaller, more complex boards — Speaker A (~0:33)
> In electronics manufacturing, PCBs are getting smaller in size and more complex in structure every year.

> As quality management supervisors, you face a tough challenge every day: how to maintain high product quality under tight time pressure.

> Right now, most factories rely on manual inspection or traditional automated optical inspection. While these methods used to be very helpful, they are starting to struggle with today’s products.


## 4. Objective & overview — Speaker A (~0:25)
> Our goal today is to show why your factory should introduce an AI-powered visual inspection system on one production line.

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

> Clearly, continuing with these outdated methods is no longer sustainable. So, how can we break this cycle of high costs and inspection errors?

- *[hand over to C · John]*


## 9. Our solution — keep the AOI, add an AI double-check — Speaker C (~0:17)
- *[C · John] [slide appears]*

> To solve these problems, we propose adding AI to our existing AOI system.

> When AOI finds a possible defect, AI checks it again.

> This can help reduce false alarms and save time.

- *[→ the line walkthrough]*


## 10. How it works on the line — 3D walkthrough — Speaker C (~0:36)
- *[3D walkthrough · each → moves the camera (about 3 s); the words change at once, so keep talking · → again skips the move · ← goes back one]*

> Now, let me show you how our system works.

- *[→ 1 · the camera]*

> First, a camera takes a picture of the PCB.

- *[→ 2 · the AI checks the AOI alarms]*

> Then, AI checks the alarms from AOI.

- *[→ 3 · board 01 result]*

> The first PCB has two alarms, but both are false alarms. So, it can move to the next stage.

- *[→ 4 · board 02]*

> Now, let’s take a closer look at the second PCB.

- *[→ the inspection screen]*

- Concept animation of the proposed pilot, rendered in Blender (animation/). Each step plays a short, sped-up part of that render; every stop is also a still, used when the video cannot play.


## 11. Inspection screen — concept demo — Speaker C (~0:33)
- *[inspection screen · board 02 with six AOI alarms]*

> This is a simulation of our AI inspection system. As you can see, AOI has found six possible defects.

- *[→ all AI results appear at once]*

> After the AI check, two are false alarms, three are real defects, and one needs further inspection.

> So, workers only need to check four areas instead of six. This helps reduce unnecessary manual work.

- *[→ back on the line]*

- Scripted concept demo (animation/demo_flags.py); board images rendered in Blender from the same 3D board as the walkthrough. Not model output. If asked: our group also trained a YOLO model on DeepPCB (bare-board defects); it is kept in demo/model and presentation/yolo_demo_legacy.html, outside the talk.


## 12. Where each board goes — Speaker C (~0:26)
- *[slide appears: the camera pulls back to both boards by itself, no key needed]*

> The first PCB moves to the next stage.

> The second PCB is sent to a worker for further inspection.

> We still need workers to make the final decision.

- *[transition to D]*

> Now that we know how the system works, let’s move on to its benefits.


## 13. Four checks instead of six — Speaker D (~0:17)
- *0:00–0:17   Point to the two cleared false alarms. Point to the four remaining checks.*

> Remember the board in John’s demo?

> The machine flagged six spots. Two were false alarms. So our inspector only had to check four.

> That’s two fewer checks on one board.

- Board 02 in the group’s simulated AOI screen, slide 11. Alerts 3 and 6 are false alarms.


## 14. Time for the harder calls — Speaker D (~0:15)
- *0:17–0:32   Point to the uncertain joint from the demo.*

> What would you do with that extra time?

> I’d take a closer look at that solder joint. Even the AI wasn’t sure about it.

- Simulated alert R22 from slide 11. The inspector image is an AI illustration supplied by D.


## 15. Manual review time at Siemens — Speaker D (~0:20)
- *0:32–0:52   Stress “sixty percent.” This is manual review time only.*

> So, does this work in a real factory?

> At its plant in Germany, Siemens added AI to four PCB assembly lines.

> The team spent sixty percent less time checking alerts by hand.

- Siemens [S1], Rastatt plant, four lines. Manual review time fell by 60%. https://resources.sw.siemens.com/en-US/case-study-siemens-rastatt/


## 16. Savings and payback — Speaker D (~0:17)
- *0:52–1:09   Round the amount when speaking. Pause before “eight months.”*

> And how much did they save?

> About a hundred and sixty thousand euros in the first year.

> It took just eight months for the system to pay for itself.

- Siemens [S1], €160,287 saved in year one and payback in eight months. https://resources.sw.siemens.com/en-US/case-study-siemens-rastatt/


## 17. What would it cost us? — Speaker D (~0:21)
- *1:09–1:30   Point to the camera. Then explain setup and upkeep.*

> Would we save that much? It depends.

> Can we use the cameras we already have?

> We’d still need to connect the software, collect and label pictures, and keep the system up to date.

- Proposed cost categories for our pilot. D supplied the AI camera illustration.


## 18. Which savings can we count? — Speaker D (~0:18)
- *1:30–1:48   Pause after the question. Only count changes we can verify.*

> Let’s start with the hours we save on checks.

> What about repairs, scrap, and returns?

> We should only count those savings if our records show the costs actually went down.

- Proposed measurements. D supplied the AI repair illustration.


## 19. When the light changes — Speaker D (~0:20)
- *1:48–2:08   Point to the glare on the right-hand image.*

> Look at these two pictures. Same board, different light.

> That small change can fool the AI.

> Inspectors can take the tricky cases. They can also check a few boards the AI passed.

- Lighting comparison using the same group render as slide 6. This illustrates a risk. We have no measured error rate for this image.


## 20. A trial on one line — Speaker D (~0:22)
- *2:08–2:30   Pause between the two questions. Hand back to Monkey.*

> That’s why I’d start with one line.

> Will the savings cover the cost? And can we do this without missing more defects?

> If the answer is yes to both, we can try more lines.

> Now, back to you, Monkey.

- Our recommendation for the pilot. D supplied the AI production line illustration.


## 21. To conclude — summary — Speaker A (~0:39)
> To conclude, let’s return to our main point : why is AI visual inspection worth trying?

> Remember the defective PCB we mentioned at the beginning? Through today’s presentation, we saw how manual inspection and traditional AOI can easily lead to missed defects or inconsistent results. We also see how an AI system works to help manufacturers catch defects more effectively. At the same time, even when we consider the implementation costs, value, and overall feasibility, it is still well worth evaluating.


## 22. Action request — small-scale trial — Speaker A (~0:18)
> Therefore, we recommend starting with a small-scale trial and deciding whether to expand after confirming the results. Before the trial begins, we can set clear evaluations,such as miss rate, false alarm rate, and inspection time.


## 23. Thank you / Q&A — Speaker A (~0:06)
> Thank you for listening. We’d be happy to take your questions

- *[Q&A — all speakers. References are on the next (appendix) slide.]*


## 24. References — Speaker —
- *Appendix for Q&A — not part of the 10-minute talk.*

