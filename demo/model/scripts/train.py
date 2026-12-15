"""Train YOLO11n on DeepPCB (CPU). Run from the work dir (mapped as W:\\ to avoid Windows MAX_PATH issues).

`time=1.5` makes Ultralytics fit the whole schedule (LR decay, close_mosaic) into 1.5 h of wall-clock
training; the epoch count is derived from the measured epoch time.
"""
import time
from ultralytics import YOLO

if __name__ == "__main__":
    t0 = time.time()
    model = YOLO("yolo11n.pt")  # COCO-pretrained nano weights (Ultralytics release asset)
    model.train(
        data="W:/yolo/deeppcb.yaml",
        imgsz=640,
        epochs=100,      # upper bound; overridden by time budget
        time=1.5,        # hours of training budget
        batch=16,
        workers=8,
        device="cpu",
        seed=0,
        deterministic=True,
        flipud=0.5,      # bare-PCB patterns have no canonical up/down
        patience=100,
        project="W:/runs",
        name="y11n_deeppcb",
        exist_ok=True,
        plots=True,
    )
    print(f"TOTAL_WALL_S {time.time() - t0:.1f}")
