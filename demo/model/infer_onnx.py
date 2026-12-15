"""Reference inference for pcb_defect_yolo.onnx (YOLO11n trained on DeepPCB).

Dependencies: onnxruntime, numpy, Pillow only (no torch / ultralytics / OpenCV).
This file is the ground truth that a JavaScript (onnxruntime-web) port must reproduce;
see preprocess_spec.md.

Usage:
  python infer_onnx.py IMAGE [IMAGE ...] [--model pcb_defect_yolo.onnx] [--conf 0.25] [--iou 0.5]
                       [--out-dir recorded] [--runs 10] [--no-png]
Writes <out-dir>/<image-stem>.json and <out-dir>/<image-stem>.png (annotated).
"""
import argparse
import json
import statistics
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_MODEL = HERE / "pcb_defect_yolo.onnx"
CLASS_NAMES = ["open", "short", "mousebite", "spur", "copper", "pin-hole"]
INPUT_SIZE = 640
PAD_VALUE = 114
DEFAULT_CONF = 0.5  # max-F1 threshold chosen on the validation split, not on test (see MODEL_CARD.md)
DEFAULT_IOU = 0.5
MAX_DET = 300
# One distinct colour per class for drawing (RGB)
COLORS = [(230, 25, 75), (60, 180, 75), (0, 130, 200), (245, 130, 48), (145, 30, 180), (240, 50, 230)]


def load_session(model_path=DEFAULT_MODEL):
    so = ort.SessionOptions()
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return ort.InferenceSession(str(model_path), so, providers=["CPUExecutionProvider"])


def letterbox_params(w, h, size=INPUT_SIZE):
    """Scale + padding exactly as Ultralytics LetterBox(auto=False, scaleup=True, center=True)."""
    r = min(size / h, size / w)
    new_w, new_h = int(round(w * r)), int(round(h * r))
    dw, dh = (size - new_w) / 2, (size - new_h) / 2
    left, top = int(round(dw - 0.1)), int(round(dh - 0.1))
    return r, new_w, new_h, left, top


def preprocess(img: Image.Image):
    """PIL image (any mode) -> float32 tensor [1,3,640,640] RGB in [0,1], plus letterbox params."""
    img = img.convert("RGB")  # DeepPCB images are 8-bit grayscale; replicate into 3 channels
    w, h = img.size
    r, new_w, new_h, left, top = letterbox_params(w, h)
    if (new_w, new_h) != (w, h):
        img = img.resize((new_w, new_h), Image.BILINEAR)
    canvas = Image.new("RGB", (INPUT_SIZE, INPUT_SIZE), (PAD_VALUE,) * 3)
    canvas.paste(img, (left, top))
    x = np.asarray(canvas, dtype=np.float32) / 255.0  # HWC, RGB
    x = np.ascontiguousarray(x.transpose(2, 0, 1)[None])  # 1x3x640x640 (NCHW)
    return x, (r, left, top, w, h)


def iou_one_to_many(box, boxes):
    x1 = np.maximum(box[0], boxes[:, 0]); y1 = np.maximum(box[1], boxes[:, 1])
    x2 = np.minimum(box[2], boxes[:, 2]); y2 = np.minimum(box[3], boxes[:, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    a = (box[2] - box[0]) * (box[3] - box[1])
    b = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    return inter / (a + b - inter + 1e-9)


def nms(boxes, scores, iou_thr):
    """Greedy NMS on one class. Returns kept indices, highest score first."""
    order = np.argsort(-scores, kind="stable")
    keep = []
    while order.size:
        i = order[0]
        keep.append(i)
        if order.size == 1:
            break
        ious = iou_one_to_many(boxes[i], boxes[order[1:]])
        order = order[1:][ious <= iou_thr]
    return keep


def postprocess(out, meta, conf_thr, iou_thr, max_det=MAX_DET):
    """out: raw model output [1, 4+nc, 8400] = (cx, cy, w, h in 640-input pixels, then per-class scores
    already passed through sigmoid). Returns list of detections in ORIGINAL image pixels."""
    r, left, top, w, h = meta
    p = out[0].T  # 8400 x (4+nc)
    cls_scores = p[:, 4:]
    cls = cls_scores.argmax(1)
    score = cls_scores[np.arange(len(p)), cls]
    m = score > conf_thr
    p, cls, score = p[m], cls[m], score[m]
    xyxy = np.stack([p[:, 0] - p[:, 2] / 2, p[:, 1] - p[:, 3] / 2,
                     p[:, 0] + p[:, 2] / 2, p[:, 1] + p[:, 3] / 2], 1)
    dets = []
    for c in np.unique(cls):  # class-wise NMS
        idx = np.where(cls == c)[0]
        for k in nms(xyxy[idx], score[idx], iou_thr):
            dets.append((float(score[idx[k]]), int(c), xyxy[idx[k]]))
    dets.sort(key=lambda d: -d[0])
    dets = dets[:max_det]
    result = []
    for s, c, b in dets:
        x1 = float(np.clip((b[0] - left) / r, 0, w)); y1 = float(np.clip((b[1] - top) / r, 0, h))
        x2 = float(np.clip((b[2] - left) / r, 0, w)); y2 = float(np.clip((b[3] - top) / r, 0, h))
        result.append({"cls": c, "label": CLASS_NAMES[c], "score": round(s, 4),
                       "box": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)]})
    return result


def detect(session, img, conf_thr=DEFAULT_CONF, iou_thr=DEFAULT_IOU):
    x, meta = preprocess(img)
    out = session.run(None, {session.get_inputs()[0].name: x})[0]
    return postprocess(out, meta, conf_thr, iou_thr)


def draw(img, dets, path):
    img = img.convert("RGB")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default(size=16)
    except TypeError:  # Pillow < 10.1
        font = ImageFont.load_default()
    for det in dets:
        x1, y1, x2, y2 = det["box"]
        col = COLORS[det["cls"] % len(COLORS)]
        d.rectangle([x1, y1, x2, y2], outline=col, width=3)
        text = f"{det['label']} {det['score']:.2f}"
        tb = d.textbbox((0, 0), text, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        ty = y1 - th - 6 if y1 - th - 6 >= 0 else y2 + 2
        tx = min(max(0, x1), img.width - tw - 6)
        d.rectangle([tx, ty, tx + tw + 6, ty + th + 6], fill=col)
        d.text((tx + 3, ty + 3 - tb[1]), text, fill=(255, 255, 255), font=font)
    if not dets:
        d.rectangle([0, 0, 190, 26], fill=(0, 140, 70))
        d.text((6, 5), "no defect detected", fill=(255, 255, 255), font=font)
    img.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--model", default=str(DEFAULT_MODEL))
    ap.add_argument("--conf", type=float, default=DEFAULT_CONF)
    ap.add_argument("--iou", type=float, default=DEFAULT_IOU)
    ap.add_argument("--out-dir", default=str(HERE / "recorded"))
    ap.add_argument("--runs", type=int, default=10, help="timed repetitions; latency = median")
    ap.add_argument("--no-png", action="store_true")
    a = ap.parse_args()
    out_dir = Path(a.out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    sess = load_session(a.model)
    for ip in a.images:
        ip = Path(ip)
        img = Image.open(ip); img.load()
        dets = detect(sess, img, a.conf, a.iou)  # warm-up + the recorded result
        times = []
        for _ in range(a.runs):
            t0 = time.perf_counter()
            again = detect(sess, img, a.conf, a.iou)
            times.append((time.perf_counter() - t0) * 1000)
            assert again == dets, "non-deterministic output"
        rec = {"image": ip.name, "width": img.width, "height": img.height, "model": Path(a.model).name,
               "conf_threshold": a.conf, "iou_threshold": a.iou,
               "latency_ms": round(statistics.median(times), 1) if times else None,
               "latency_note": f"median of {a.runs} runs, end-to-end (preprocess+onnxruntime CPU+postprocess), "
                               "single image, after 1 warm-up run",
               "detections": dets}
        (out_dir / f"{ip.stem}.json").write_text(json.dumps(rec, indent=2))
        if not a.no_png:
            draw(img, dets, out_dir / f"{ip.stem}.png")
        print(f"{ip.name}: {len(dets)} detections, median {rec['latency_ms']} ms")


if __name__ == "__main__":
    main()
