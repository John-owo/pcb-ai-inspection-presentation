"""Export best.pt to ONNX (opset 17, static 1x3x640x640, no NMS, simplified) and check parity with PyTorch.

Parity checks
a) raw tensor: same preprocessed input -> PyTorch model output vs onnxruntime output (max abs diff)
b) end-to-end: Ultralytics predict (PyTorch, its own cv2 preprocessing + NMS) vs infer_onnx.py
   (Pillow preprocessing + numpy NMS) at the same conf/iou: boxes matched by class + IoU, score diffs.

Usage: python export_and_check.py <best.pt> <out.onnx> <conf> <iou> <img> [<img> ...]
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import onnx
import torch
from PIL import Image
from ultralytics import YOLO

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import infer_onnx as R  # noqa: E402

pt, out_onnx, conf, iou = sys.argv[1], Path(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
imgs = sys.argv[5:]

model = YOLO(pt)
f = model.export(format="onnx", imgsz=640, opset=17, dynamic=False, simplify=True, nms=False, batch=1)
shutil.copy2(f, out_onnx)
m = onnx.load(str(out_onnx))
onnx.checker.check_model(m)
io = {"inputs": [(i.name, [d.dim_value for d in i.type.tensor_type.shape.dim]) for i in m.graph.input],
      "outputs": [(o.name, [d.dim_value for d in o.type.tensor_type.shape.dim]) for o in m.graph.output],
      "opset": [(o.domain, o.version) for o in m.opset_import],
      "metadata": {p.key: p.value for p in m.metadata_props}}
print(json.dumps(io, indent=1))

sess = R.load_session(out_onnx)
tm = model.model.float().eval()
report = {"io": io, "images": []}
for ip in imgs:
    img = Image.open(ip); img.load()
    x, meta = R.preprocess(img)
    with torch.no_grad():
        y_pt = tm(torch.from_numpy(x))
        y_pt = (y_pt[0] if isinstance(y_pt, (list, tuple)) else y_pt).numpy()
    y_ox = sess.run(None, {sess.get_inputs()[0].name: x})[0]
    raw_diff = float(np.abs(y_pt - y_ox).max())
    d_pt_tensor = R.postprocess(y_pt, meta, conf, iou)
    d_ox = R.postprocess(y_ox, meta, conf, iou)
    # Ultralytics end-to-end (cv2 decode + its own letterbox + torchvision NMS)
    r = model.predict(ip, imgsz=640, conf=conf, iou=iou, device="cpu", verbose=False)[0]
    d_ul = [{"cls": int(c), "score": float(s), "box": b.tolist()}
            for c, s, b in zip(r.boxes.cls, r.boxes.conf, r.boxes.xyxy)]
    # match ultralytics vs onnx detections
    unmatched, max_sd, max_bd = 0, 0.0, 0.0
    pool = list(d_ox)
    for d in d_ul:
        cands = [(np.abs(np.array(d["box"]) - np.array(o["box"])).max(), k) for k, o in enumerate(pool)
                 if o["cls"] == d["cls"]]
        if not cands:
            unmatched += 1; continue
        bd, k = min(cands)
        if bd > 5:
            unmatched += 1; continue
        max_bd = max(max_bd, float(bd)); max_sd = max(max_sd, abs(d["score"] - pool[k]["score"]))
        pool.pop(k)
    rec = {"image": Path(ip).name, "raw_output_max_abs_diff_torch_vs_onnx": raw_diff,
           "n_det_torch_same_pipeline": len(d_pt_tensor), "n_det_onnx": len(d_ox), "n_det_ultralytics": len(d_ul),
           "same_dets_torch_vs_onnx_same_pipeline": [(d["cls"], d["box"]) for d in d_pt_tensor] ==
                                                    [(d["cls"], d["box"]) for d in d_ox],
           "ultralytics_dets_unmatched_in_onnx": unmatched, "onnx_dets_unmatched_in_ultralytics": len(pool),
           "max_box_coord_diff_px": round(max_bd, 3), "max_score_diff": round(max_sd, 5)}
    report["images"].append(rec)
    print(rec)
Path(out_onnx).with_suffix(".parity.json").write_text(json.dumps(report, indent=1))
