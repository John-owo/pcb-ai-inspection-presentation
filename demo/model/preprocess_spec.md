# pcb_defect_yolo.onnx: pre/post-processing spec (for an onnxruntime-web port)

The reference implementation is `infer_onnx.py` (onnxruntime + numpy + Pillow). A JavaScript port must
reproduce it step by step. Everything below was read from the exported model and the reference code.
The numbers come from real runs; none are illustrative.

## Model I/O

| | name | dtype | shape | notes |
|---|---|---|---|---|
| input | `images` | float32 | `[1, 3, 640, 640]` | NCHW, RGB, values in [0, 1] |
| output | `output0` | float32 | `[1, 10, 8400]` | 4 box values + 6 class scores per anchor; **no NMS inside the graph** |

- ONNX opset 17, static shapes, simplified with onnxslim (Ultralytics 8.4.239 exporter). File size 10.67 MB (fp32).
- Classes (index → label): `0 open, 1 short, 2 mousebite, 3 spur, 4 copper (spurious copper), 5 pin-hole`.
- The 8400 anchors are the 80×80 (stride 8), 40×40 (stride 16) and 20×20 (stride 32) grids, concatenated in that
  order. You do **not** need the grid to decode: the boxes are already decoded into input-pixel units.

## Pre-processing

1. Decode the image. The DeepPCB images are 8-bit **grayscale** JPEGs, 640×640. Convert to RGB by copying the gray
   value into R, G and B. In a browser, `canvas.getContext('2d').drawImage(img, …)` + `getImageData` already gives
   R=G=B for a grayscale JPEG. Ignore the alpha channel.
2. Letterbox to 640×640 (Ultralytics `LetterBox`, `auto=False`, `scaleup=True`, centred):
   - `r = min(640 / h, 640 / w)`; `new_w = round(w * r)`, `new_h = round(h * r)`
   - `dw = (640 - new_w) / 2`, `dh = (640 - new_h) / 2`; `left = round(dw - 0.1)`, `top = round(dh - 0.1)`
   - resize bilinearly to `new_w × new_h` and paste at `(left, top)` on a 640×640 canvas filled with RGB (114,114,114).
   - **For the demo samples (already 640×640): r = 1, left = top = 0, no resize and no padding.** Draw the image
     1:1. Do not let the canvas rescale it, and do not apply CSS scaling to the canvas you read pixels from.
3. Normalise: `value / 255.0` as float32. No mean/std subtraction.
4. Layout: HWC → CHW (planar): `tensor[c*640*640 + y*640 + x] = pixel[y][x][c] / 255`, with channel order R, G, B.
   (For grayscale input all three planes are identical, so channel order cannot cause a mismatch here.)

## Output decoding

`output0` is channel-major. For anchor `i` (0 ≤ i < 8400), with `N = 8400`:

```
cx = out[0*N + i]; cy = out[1*N + i]; w = out[2*N + i]; h = out[3*N + i]   // input-pixel units (0..640)
score_c = out[(4 + c)*N + i]  for c = 0..5                                  // already sigmoid-ed, in [0,1]
```

1. For each anchor: `cls = argmax_c score_c`, `score = max_c score_c` (single label per anchor).
2. Keep anchors with `score > conf_threshold` (strictly greater).
3. Box to corners: `x1 = cx - w/2, y1 = cy - h/2, x2 = cx + w/2, y2 = cy + h/2`.
4. **Class-wise greedy NMS**: for each class independently, sort by score descending (stable), take the best box and
   drop the remaining boxes of the *same class* whose IoU with it is `> iou_threshold`; repeat.
   IoU = inter / (areaA + areaB − inter), with no +1 pixel convention.
5. Merge all classes, sort by score descending, keep at most 300.
6. Map back to original pixels: `x = (x_in − left) / r`, `y = (y_in − top) / r`, then clip to `[0, w]` / `[0, h]`.
   For 640×640 inputs this is the identity apart from clipping.
7. The reference JSON rounds scores to 4 decimals and box coordinates to 1 decimal.

## Thresholds used for the demo

- `conf_threshold = 0.50`. This is the maximum-F1 threshold on the **validation** split, using IoU ≥ 0.5 and the
  same class, with a 0.05-step sweep. The held-out test split was not used to choose it.
- `iou_threshold = 0.50` (NMS).

## Parity test

A port passes when, for each sample below, it produces **the same number of detections with the same classes**,
each box within ±1 px and each score within ±0.01 of the reference. Small differences are expected
because the JPEG decoder (browser versus libjpeg in Pillow) and the WASM/WebGL kernels are not bit-identical. A
detection whose score lies within ~0.01 of 0.50 could legitimately flip; the closest one in these samples is
0.5147 (board-B_defect).

Tensor-level checks (reference values from Pillow decoding):

| sample | mean of input tensor | sum of input tensor | max class score over all anchors | anchors with score > 0.5 (before NMS) | argmax anchor index |
|---|---|---|---|---|---|
| board-A_good.jpg | 0.651016 | 799968.0 | 0.6750 | 22 | 3076 |
| board-A_defect.jpg | 0.654638 | 804419.4 | 0.9312 | 55 | 525 |
| board-B_good.jpg | 0.560330 | 688533.6 | 0.7380 | 60 | 4189 |
| board-B_defect.jpg | 0.556331 | 683619.3 | 0.8706 | 116 | 828 |

PyTorch-vs-ONNX check (`training/test_eval/pcb_defect_yolo.parity.json`): on these 4 samples plus 2 other test
images, the maximum absolute raw-output difference was 0.0065. The same decode on both outputs gave identical
detection lists. Ultralytics' own `predict` (OpenCV decoding, torchvision NMS) matched every detection within
0.05 px and 5e-5 score (checked at conf 0.25, IoU 0.5).

## Expected detections (conf 0.50, IoU 0.50): the real output of `infer_onnx.py`

These are copied programmatically from `recorded/*.json`. Each sample image is a 640×640 grayscale JPEG.

### board-A_good.jpg (0 ground-truth defects; 4 detections; median latency 36.2 ms)

| # | cls | label | score | box [x1, y1, x2, y2] | vs ground truth (IoU ≥ 0.5, same class) |
|---|---|---|---|---|---|
| 1 | 5 | pin-hole | 0.6750 | [260.4, 285.7, 303.7, 328.6] | **false positive** (defect-free template) |
| 2 | 5 | pin-hole | 0.6617 | [260.5, 202.3, 303.9, 244.5] | **false positive** (defect-free template) |
| 3 | 5 | pin-hole | 0.5662 | [261.2, 118.1, 304.1, 161.6] | **false positive** (defect-free template) |
| 4 | 5 | pin-hole | 0.5354 | [262.0, 36.2, 303.4, 76.5] | **false positive** (defect-free template) |

### board-A_defect.jpg (6 ground-truth defects; 7 detections; median latency 39.2 ms)

| # | cls | label | score | box [x1, y1, x2, y2] | vs ground truth (IoU ≥ 0.5, same class) |
|---|---|---|---|---|---|
| 1 | 5 | pin-hole | 0.9312 | [333.1, 36.9, 388.6, 68.0] | TP (IoU 0.83) |
| 2 | 2 | mousebite | 0.9010 | [200.6, 222.3, 242.4, 266.1] | TP (IoU 0.85) |
| 3 | 1 | short | 0.8863 | [402.4, 319.5, 435.6, 381.1] | TP (IoU 0.80) |
| 4 | 4 | copper | 0.8700 | [357.5, 166.0, 399.7, 201.9] | TP (IoU 0.85) |
| 5 | 0 | open | 0.8538 | [280.3, 351.6, 341.0, 408.9] | TP (IoU 0.95) |
| 6 | 3 | spur | 0.8162 | [214.0, 163.9, 254.1, 204.5] | TP (IoU 0.84) |
| 7 | 5 | pin-hole | 0.6195 | [260.1, 196.4, 304.7, 242.7] | **false positive** |

Missed ground-truth defects: none

### board-B_good.jpg (0 ground-truth defects; 10 detections; median latency 35.7 ms)

| # | cls | label | score | box [x1, y1, x2, y2] | vs ground truth (IoU ≥ 0.5, same class) |
|---|---|---|---|---|---|
| 1 | 5 | pin-hole | 0.7380 | [211.1, 411.6, 243.7, 441.9] | **false positive** (defect-free template) |
| 2 | 5 | pin-hole | 0.7242 | [211.2, 148.5, 242.1, 178.5] | **false positive** (defect-free template) |
| 3 | 5 | pin-hole | 0.7206 | [614.5, 440.7, 640.0, 471.2] | **false positive** (defect-free template) |
| 4 | 5 | pin-hole | 0.6733 | [477.0, 441.7, 508.0, 472.4] | **false positive** (defect-free template) |
| 5 | 5 | pin-hole | 0.6532 | [614.5, 176.5, 640.0, 207.7] | **false positive** (defect-free template) |
| 6 | 5 | pin-hole | 0.6516 | [340.5, 177.0, 370.6, 207.8] | **false positive** (defect-free template) |
| 7 | 5 | pin-hole | 0.5933 | [477.0, 177.4, 507.2, 208.3] | **false positive** (defect-free template) |
| 8 | 5 | pin-hole | 0.5824 | [570.6, 569.0, 603.5, 600.7] | **false positive** (defect-free template) |
| 9 | 5 | pin-hole | 0.5533 | [340.5, 441.1, 371.3, 471.6] | **false positive** (defect-free template) |
| 10 | 5 | pin-hole | 0.5296 | [572.3, 42.3, 601.7, 70.7] | **false positive** (defect-free template) |

### board-B_defect.jpg (9 ground-truth defects; 17 detections; median latency 37.1 ms)

| # | cls | label | score | box [x1, y1, x2, y2] | vs ground truth (IoU ≥ 0.5, same class) |
|---|---|---|---|---|---|
| 1 | 2 | mousebite | 0.8706 | [209.3, 66.5, 236.7, 97.8] | TP (IoU 0.90) |
| 2 | 1 | short | 0.8615 | [569.1, 397.9, 607.3, 436.5] | TP (IoU 0.72) |
| 3 | 4 | copper | 0.8609 | [29.3, 218.0, 63.1, 251.7] | TP (IoU 0.94) |
| 4 | 2 | mousebite | 0.8283 | [389.8, 71.5, 418.4, 99.7] | TP (IoU 0.90) |
| 5 | 5 | pin-hole | 0.8209 | [247.3, 143.2, 274.1, 170.8] | TP (IoU 0.94) |
| 6 | 3 | spur | 0.8119 | [215.7, 182.9, 257.8, 216.8] | TP (IoU 0.82) |
| 7 | 5 | pin-hole | 0.7988 | [211.2, 148.3, 241.1, 180.1] | **false positive** |
| 8 | 0 | open | 0.7354 | [465.4, 320.1, 498.0, 365.3] | TP (IoU 0.80) |
| 9 | 5 | pin-hole | 0.7315 | [210.7, 412.1, 241.9, 444.0] | **false positive** |
| 10 | 5 | pin-hole | 0.6714 | [614.1, 176.3, 640.0, 207.7] | **false positive** |
| 11 | 5 | pin-hole | 0.6625 | [614.6, 441.3, 640.0, 471.7] | **false positive** |
| 12 | 5 | pin-hole | 0.6605 | [477.9, 441.9, 508.8, 472.6] | **false positive** |
| 13 | 5 | pin-hole | 0.6285 | [476.7, 177.2, 508.3, 208.3] | **false positive** |
| 14 | 5 | pin-hole | 0.6261 | [340.0, 441.6, 371.1, 472.4] | **false positive** |
| 15 | 5 | pin-hole | 0.5888 | [340.0, 177.2, 370.9, 208.4] | **false positive** |
| 16 | 5 | pin-hole | 0.5296 | [568.5, 40.6, 599.9, 71.8] | **false positive** |
| 17 | 5 | pin-hole | 0.5147 | [568.7, 570.6, 600.0, 601.9] | **false positive** |

Missed ground-truth defects: open [80, 284, 114, 317]; short [291, 273, 336, 304]

Observation (real behaviour, not edited): every false positive in these four samples is a `pin-hole` box on a legitimate plated through-hole or via. On the held-out test split this is also the most common false alarm. See MODEL_CARD.md.
