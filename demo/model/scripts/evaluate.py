"""Threshold selection (validation split) and held-out test evaluation of the exported ONNX model.

Steps
1. Run the ONNX reference pipeline (infer_onnx.py) at a low conf on the 100 *validation* images and pick the
   confidence threshold that maximises F1 (IoU>=0.5, same class). The test split is NOT used for this choice.
2. On the 500 held-out *test* tested images, at the chosen conf/iou: TP/FP/FN, precision, recall, F1
   (IoU>=0.5 same class), the DeepPCB-benchmark-style variant (IoU>0.33 same class), class-agnostic misses,
   per-class recall, and image-level checks.
3. On the 500 held-out *test* defect-free template images: how many images get >=1 detection (false alarm).

Usage: python evaluate.py <yolo_dir> <onnx_model> <out_json> [iou]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import infer_onnx as R  # noqa: E402

YOLO = Path(sys.argv[1]); MODEL = sys.argv[2]; OUT = Path(sys.argv[3])
IOU_NMS = float(sys.argv[4]) if len(sys.argv) > 4 else R.DEFAULT_IOU
NC = len(R.CLASS_NAMES)


def load_gt(label_path, w=640, h=640):
    gts = []
    if label_path.exists():
        for line in label_path.read_text().split("\n"):
            if line.strip():
                c, cx, cy, bw, bh = line.split()
                cx, cy, bw, bh = float(cx) * w, float(cy) * h, float(bw) * w, float(bh) * h
                gts.append((int(c), np.array([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2])))
    return gts


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1]); x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter + 1e-9)


def match(dets, gts, thr, same_class=True, strict_gt=False):
    """Greedy: detections in score order, each takes the best unmatched GT. Returns tp, fp, matched-gt flags."""
    used = [False] * len(gts)
    tp = fp = 0
    for d in sorted(dets, key=lambda d: -d["score"]):
        best, bj = 0.0, -1
        for j, (c, g) in enumerate(gts):
            if used[j] or (same_class and c != d["cls"]):
                continue
            v = iou(d["box"], g)
            if v > best:
                best, bj = v, j
        ok = bj >= 0 and (best > thr if strict_gt else best >= thr)
        if ok:
            used[bj] = True; tp += 1
        else:
            fp += 1
    return tp, fp, used


def run_split(sess, img_dir, lab_dir, conf):
    res = []
    for p in sorted(Path(img_dir).glob("*.jpg")):
        img = Image.open(p); img.load()
        dets = R.detect(sess, img, conf, IOU_NMS)
        gts = load_gt(Path(lab_dir) / (p.stem + ".txt")) if lab_dir else []
        res.append((p.name, dets, gts))
    return res


def prf(res, conf, thr=0.5, same_class=True, strict=False):
    TP = FP = FN = 0
    cls_tp = np.zeros(NC); cls_n = np.zeros(NC)
    for _, dets, gts in res:
        dets = [d for d in dets if d["score"] > conf]
        tp, fp, used = match(dets, gts, thr, same_class, strict)
        TP += tp; FP += fp; FN += len(gts) - sum(used)
        for (c, _), u in zip(gts, used):
            cls_n[c] += 1; cls_tp[c] += u
    P = TP / (TP + FP) if TP + FP else 0.0
    Rc = TP / (TP + FN) if TP + FN else 0.0
    F = 2 * P * Rc / (P + Rc) if P + Rc else 0.0
    return {"TP": TP, "FP": FP, "FN": FN, "precision": round(P, 4), "recall": round(Rc, 4), "f1": round(F, 4),
            "per_class_recall": {R.CLASS_NAMES[i]: round(cls_tp[i] / cls_n[i], 4) for i in range(NC)},
            "per_class_gt": {R.CLASS_NAMES[i]: int(cls_n[i]) for i in range(NC)}}


def main():
    sess = R.load_session(MODEL)
    # 1. threshold selection on the validation split
    val = run_split(sess, YOLO / "images/val", YOLO / "labels/val", 0.01)
    sweep = []
    for conf in np.round(np.arange(0.05, 0.951, 0.05), 2):
        m = prf(val, conf)
        sweep.append({"conf": float(conf), "precision": m["precision"], "recall": m["recall"], "f1": m["f1"]})
    best = max(sweep, key=lambda s: (s["f1"], s["conf"]))
    conf = best["conf"]
    print("val sweep best:", best)

    # 2. held-out test split, tested images
    test = run_split(sess, YOLO / "images/test", YOLO / "labels/test", conf)
    m50 = prf(test, conf, 0.5)
    m33 = prf(test, conf, 0.33, strict=True)  # DeepPCB benchmark criterion: IoU > 0.33, same class
    agn = prf(test, conf, 0.5, same_class=False)
    imgs_no_det = sum(1 for _, d, _ in test if not d)
    imgs_with_miss = 0
    for _, dets, gts in test:
        _, _, used = match(dets, gts, 0.5, False)
        imgs_with_miss += (not all(used))
    # 3. held-out test split, defect-free templates
    temps = run_split(sess, YOLO / "test_templates", None, conf)
    fa_imgs = [(n, d) for n, d, _ in temps if d]
    out = {
        "model": Path(MODEL).name,
        "nms_iou": IOU_NMS,
        "conf_selection": {"rule": "max F1 (IoU>=0.5, same class) on the 100-image validation split "
                                   "(carved from official trainval); ties -> higher conf",
                           "chosen_conf": conf, "sweep": sweep},
        "test_tested_images": {
            "n_images": len(test), "n_gt_boxes": sum(len(g) for _, _, g in test),
            "iou0.5_same_class": m50, "iou>0.33_same_class_deeppcb_criterion": m33,
            "iou0.5_class_agnostic": agn,
            "images_with_zero_detections": imgs_no_det,
            "images_with_at_least_one_missed_defect_class_agnostic_iou0.5": imgs_with_miss,
        },
        "test_template_images": {
            "n_images": len(temps),
            "images_with_any_detection_false_alarm": len(fa_imgs),
            "false_alarm_rate": round(len(fa_imgs) / len(temps), 4),
            "total_false_boxes": sum(len(d) for _, d in fa_imgs),
            "false_alarm_examples": [{"image": n, "detections": d} for n, d in fa_imgs[:20]],
        },
    }
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "conf_selection"}, indent=1)[:4000])


if __name__ == "__main__":
    main()
