# Model card: `pcb_defect_yolo.onnx` (YOLO11n, bare-PCB defect detector trained on DeepPCB)

This is a small, real object-detection model trained for a classroom demo of the talk "AI-Powered PCB Visual
Inspection". The scripts and logs in this folder produced every number below. Nothing is simulated,
hand-edited or rounded in our favour. It is a teaching artefact, **not** a production inspection system.

## 1. Data

**Dataset.** DeepPCB (S. Tang, F. He, X. Huang, J. Yang, *Online PCB Defect Detector On A New PCB Defect
Dataset*, arXiv:1902.06197, 2019). Source: <https://github.com/tangsanli5201/DeepPCB>, shallow clone of commit
`08e98c4db5922613fb97176eb3d6497d48260cb1` (2018-12-19).
- 1,500 pairs of 640×640 8-bit grayscale **binarised** images of **bare** (unpopulated) PCBs. Each pair has a
  defect-free *template* and an aligned *tested* image. They are crops of ~16k×16k linear-CCD scans at about
  48 px/mm. The README says most defects are **artificial**, added manually so that each tested image has
  3–12 defects.
- 6 classes. The annotation `type` is 1–6, so YOLO class = type − 1: `open, short, mousebite, spur, copper`
  (spurious copper), `pin-hole`. The class mapping was checked against the README. The files are
  space-separated, not comma-separated as the README says.

**License / terms.** The repository carries an **MIT License** (© 2018 tangsanli5201). However, the README ends
with "You can only use this dataset for research purpose." We therefore treat the data as
**research/educational use only**. A classroom demo fits that. Commercial reuse of the data, or of models
trained on it, should not be assumed. Cite the paper above when showing results.

**Model/tooling license.** Training used Ultralytics 8.4.239 (AGPL-3.0) starting from Ultralytics' COCO-pretrained
`yolo11n.pt`. Ultralytics states that models trained and exported with its software fall under AGPL-3.0
unless you hold an Enterprise licence. That is fine for a non-commercial classroom demo.

**Splits** (`scripts/prepare_deeppcb.py`, manifest in `training/split_manifest.json`):

| split | source | tested images | boxes | extra |
|---|---|---|---|---|
| train | official `trainval.txt` minus val | 900 | 6,162 | + 150 defect-free **templates** from these train pairs, added as unlabelled background images (see note) |
| val | random 100 of official `trainval.txt` (seed 0) | 100 | 711 | used for model selection and for choosing the confidence threshold |
| test | official `test.txt` | 500 | 3,140 | **fully held out**: never used for training, checkpoint selection or threshold choice. The 500 matching test templates are used only for the false-alarm check |

Deviation from the default plan: the 150 background templates. Without them the detector would never see a
known-good board. Only train-portion templates were used, so the held-out test templates stay unseen.

Note on distribution shift: 332 of the 500 test images come from board groups (`12000`, `12100`, `12300`,
`90100`) that do **not** appear in `trainval`. The val split comes from the same boards as train. Val metrics are
therefore optimistic, and the test metrics partly measure transfer to unseen board layouts.

## 2. Model and training

- Architecture: **Ultralytics YOLO11n** detection (2,598,266 parameters after fusing, 6.4 GFLOPs at 640),
  initialised from COCO-pretrained `yolo11n.pt`. Input 640×640×3. Grayscale images are replicated into 3 channels.
- Hyper-parameters (`training/args.yaml`): imgsz 640, batch 16, workers 8, optimizer auto (it chose AdamW, lr 0.001,
  momentum 0.9), Ultralytics default augmentation (mosaic, HSV, translate/scale, fliplr 0.5) plus **flipud 0.5**,
  close_mosaic 10, seed 0, deterministic.
- Budget: `time=1.5` h. Ultralytics derived a 21-epoch schedule from the first epochs and **stopped after 16 epochs
  when the 1.5 h budget expired** (1.509 h). Epochs 7–8 took about 12–13 min instead of the usual 4–5 min, probably
  because of other load on the PC, which cost epochs. The whole script took 5,474.8 s wall time, including setup
  and the final validation.
- Checkpoint: `best.pt` = **epoch 13** (best Ultralytics fitness on val: mAP50 0.985, mAP50-95 0.755).
- Hardware/software: Intel i5-12600K CPU only (the AMD Radeon GPU was not used; no CUDA), 40 GB RAM, Windows 11,
  Python 3.12.10, torch 2.15.0+cpu, ultralytics 8.4.239, onnx 1.23.2, onnxruntime 1.32.0.
- Training curves: `training/results.csv`, `training/results.png`, val PR/F1 curves and confusion matrices in
  `training/`.

## 3. Export

`pcb_defect_yolo.onnx`: opset 17, static input `images` [1,3,640,640] float32, output `output0` [1,10,8400],
no NMS in the graph, simplified with onnxslim. 10.67 MB, SHA-256 `868c58ec…5fad8904`.
(`best.pt` SHA-256 `6fc20840…1dd212`.)

Parity (`training/test_eval/pcb_defect_yolo.parity.json`):
- PyTorch vs ONNX raw output on the same input: max abs diff ≤ 0.0065 on 6 images. Both gave identical detection lists.
- Ultralytics end-to-end `predict` (OpenCV + torchvision NMS) vs `infer_onnx.py` (Pillow + numpy NMS): the same
  detections on all 6 images, within 0.05 px and 5e-5 score.

## 4. Results on the held-out official test split (500 image pairs)

### 4a. Ranking metrics

From the Ultralytics validator on `best.pt`, conf 0.001 and NMS IoU 0.7
(`training/test_eval/test_metrics_ultralytics_pt.json`):

| class | AP50 | AP50-95 |
|---|---|---|
| open | 0.974 | 0.667 |
| short | 0.889 | 0.592 |
| mousebite | 0.974 | 0.728 |
| spur | 0.961 | 0.710 |
| copper | 0.981 | 0.875 |
| pin-hole | 0.984 | 0.850 |
| **all** | **0.960** | **0.737** |

For context only, not like-for-like: the DeepPCB authors report 98.6 % mAP for their own pair-based
(template + tested) model under a looser IoU > 0.33 criterion.

### 4b. At the deployed operating point

Conf **0.50**, NMS IoU **0.50**, run through the ONNX reference pipeline (`training/test_eval/eval_onnx.json`).
The threshold was chosen **on val** as the max-F1 point of a 0.05-step sweep (val P 0.951, R 0.954, F1 0.952).

| matching criterion | TP | FP | FN | precision | recall | F1 |
|---|---|---|---|---|---|---|
| IoU ≥ 0.5, same class | 2,929 | 305 | 211 | **0.906** | **0.933** | **0.919** |
| IoU > 0.33, same class (DeepPCB benchmark rule) | 2,934 | 300 | 206 | 0.907 | 0.934 | 0.921 |
| IoU ≥ 0.5, class ignored | 2,953 | 281 | 187 | 0.913 | 0.940 | 0.927 |

Per-class recall (IoU ≥ 0.5, same class): open 0.923, short 0.856, mousebite 0.944, spur 0.919, copper 0.966,
pin-hole 0.994. False positives on tested images by predicted class: pin-hole 139, short 104, open 28,
mousebite 17, copper 11, spur 6.

### 4c. Image-level checks (conf 0.50)

- **Defect-free test templates: 157 of 500 (31.4 %) get at least one detection**, i.e. a false alarm,
  with 304 false boxes in total. Most are `pin-hole` boxes on **legitimate plated through-holes/vias** (139) and
  `short` boxes (132). The same check on the 100 val templates gives 24 / 100.
- Tested (defective) images: 500 / 500 get at least one detection. However, **137 / 500 (27.4 %) have at least one
  ground-truth defect missed**, and 187 of 3,140 defects (6.0 %) are missed even when class is ignored
  (211 / 3,140 = 6.7 % class-aware).
- As a good/bad board classifier, this means ~100 % sensitivity but only ~69 % specificity. On real
  inspection lines false calls are costly, so this would not be acceptable there.
- Threshold sensitivity on the test templates, reported for information only and **not** used to pick the
  threshold. Images with a false alarm out of 500: 0.25 → 266, 0.40 → 192, 0.50 → 157, 0.60 → 110,
  0.70 → 66, 0.75 → 41, 0.80 → 20 (`training/test_eval/false_alarm_analysis.json`). Raising the threshold
  trades these against missed defects; on val, recall falls from 0.954 at 0.50 to 0.817 at 0.75.

Why it happens: the model sees **one image only**. It never compares the tested image with its template, which is
how DeepPCB's own method and classic bare-board AOI work. A round white hole inside copper looks like a pin-hole
whether it was drilled on purpose or not. Likely fixes we did not have time to try: feeding the template as
extra channels or using template-difference, more background templates, longer training.

## 5. Demo samples and recorded outputs

**Selection rule**, fixed and applied before any model output was seen: among the official **test-split** tested
images that contain all 6 defect classes, take the first image ID from each of the first two board groups.
That gives `00041204` (group00041) → board-A and `12000001` (group12000) → board-B. Each comes with its own
defect-free template. No sample was swapped after seeing results.

| file | DeepPCB source | ground truth | recorded detections (conf 0.5) |
|---|---|---|---|
| `samples/board-A_good.jpg` | 00041204_temp | 0 | **4 false positives** (pin-hole on 4 drill holes, scores 0.54–0.68) |
| `samples/board-A_defect.jpg` | 00041204_test | 6 | 7 detections: **all 6 defects found** (IoU ≥ 0.5, same class) + 1 false pin-hole on a drill hole |
| `samples/board-B_good.jpg` | 12000001_temp | 0 | **10 false positives** (pin-hole on drill holes, 0.53–0.74) |
| `samples/board-B_defect.jpg` | 12000001_test | 9 | 17 detections: **7 of 9 found**. Missed: open [80,284,114,317] and short [291,273,336,304]. Plus 10 false pin-holes on drill holes |

Ground-truth boxes: `samples/ground_truth.json`, drawn in `samples/*_groundtruth.png`. Recorded model outputs (the
"pre-recorded real output" fallback): `recorded/<name>.json` and `recorded/<name>.png`. They are compared
with ground truth in `recorded/summary_vs_ground_truth.json` and in the tables in `preprocess_spec.md`.

Honest framing for the demo: the template images do **not** come back clean. That is the real behaviour of this
model, and a useful teaching point about false calls. Do not present them as "no defect found". If a clean result
is wanted for the "good board" case, that requires changing the threshold after seeing these samples.
That would be cherry-picking and would have to be disclosed as such; we did not do it.

## 6. Latency

`infer_onnx.py`, onnxruntime 1.32.0 CPUExecutionProvider on an i5-12600K. End-to-end time covers JPEG already
decoded, pre-processing, inference and NMS, for one 640×640 image. Median of 10 runs after 1 warm-up:
**35.7–39.2 ms** per image (board-A_good 36.2, board-A_defect 39.2, board-B_good 35.7, board-B_defect 37.1 ms).
Browser onnxruntime-web (WASM) will be slower. It has not been measured here.

## 7. Limitations: read before presenting

- **Bare boards only.** The data is binarised, registered, 48 px/mm crops of bare copper patterns. It is **not**
  photos of assembled boards. Colour, solder mask, silkscreen, components and lighting are absent.
- It detects six copper-pattern anomalies only: open, short (copper bridge), mousebite, spur, spurious copper and
  pin-hole. It does **not** detect missing components, misplaced or rotated components, wrong polarity,
  tombstoning, or any solder-joint defect (bridges, insufficient/excess solder, voids). It cannot, because none of
  these exist in its training data.
- Most training and test defects are **artificially added** by the dataset authors. Performance on natural
  defects is unknown.
- Fixed 640×640 input at about 48 px/mm. Other resolutions or scales are untested.
- **Not validated on any factory or customer data.** No real production line was involved.
- High false-alarm rate on defect-free boards: 31.4 % of test templates at conf 0.5, mostly legitimate holes called
  "pin-hole".
- Short training: 16 epochs on CPU. More training or a pair-based design would likely improve it.
- **2–4 demo images prove nothing about generalisation.** Only the 500-image held-out numbers in §4 do, and those
  only for DeepPCB-like images.

## 8. Mismatch with speaker C's script

The script says the model identifies "missing components, incorrect component positions, and soldering defects".
**This model does none of these three:**

| claim in script | does our model do it? |
|---|---|
| missing components | **No.** It was trained on bare, unpopulated boards; there are no components in the data. |
| incorrect component positions | **No.** Same reason. |
| soldering defects | **No.** There is no solder in the data. Its `short` class is a copper short on the bare board, **not** a solder bridge. |
| (what it actually does) | Localises and classifies 6 bare-board copper defects (open, short, mousebite, spur, spurious copper, pin-hole) on binarised DeepPCB-style images. |

Suggested wording: "Our demo model inspects **bare PCBs** for copper-pattern defects such as opens, shorts and
pin-holes. Detecting missing or misplaced components and solder defects on assembled boards works the same way
in principle, but needs a different dataset that we did not train on."

## 9. Reproduction

The scripts live in `scripts/`: `prepare_deeppcb.py` converts the data and makes the splits, `train.py` trains,
`export_and_check.py` exports to ONNX and checks parity, and `evaluate.py` picks the threshold and runs the
test evaluation. Run inference with `infer_onnx.py`. The working area `work/` holds the venv, the DeepPCB clone,
the YOLO dataset and the runs. Windows MAX_PATH broke torch DLL loading at this deep path, so `work/` was mapped
to a short drive with `subst W: <…>\demo\model\work`, and the scripts reference `W:/…` paths. Recreate
that mapping, or edit the paths, to re-run. Ultralytics also wrote its settings file to
`%APPDATA%\Ultralytics\settings.json` (analytics `sync` set to False).
