"""Convert DeepPCB (Tang et al., 2019) annotations to Ultralytics YOLO format.

Splits
- official trainval.txt (1000 pairs) -> train (900) + val (100), seeded random split (seed 0)
- official test.txt (500 pairs)      -> test, fully held out (never used for training or model selection)

Images used for detection training are the *tested* images (`*_test.jpg`).
Additionally, 150 defect-free *template* images (`*_temp.jpg`) from the train portion only
are added as background images (no labels) so the model also sees known-good boards.
Test-split templates are kept aside for the image-level false-alarm check.

DeepPCB annotation line: "x1 y1 x2 y2 type" (space separated in the files; README says comma),
type: 1 open, 2 short, 3 mousebite, 4 spur, 5 copper (spurious copper), 6 pin-hole.
YOLO class id = type - 1.
"""
import json
import random
import re
import shutil
import sys
from pathlib import Path

SRC = Path(sys.argv[1])  # .../DeepPCB/PCBData
OUT = Path(sys.argv[2])  # .../work/yolo
NAMES = ["open", "short", "mousebite", "spur", "copper", "pin-hole"]
W = H = 640
N_VAL = 100
N_BG = 150
SEED = 0


def read_list(name):
    pairs = []
    for line in (SRC / name).read_text().split("\n"):
        line = line.strip()
        if not line:
            continue
        img, ann = line.split()
        stem = Path(img).stem  # e.g. 20085000
        test_img = SRC / Path(img).parent / f"{stem}_test.jpg"
        temp_img = SRC / Path(img).parent / f"{stem}_temp.jpg"
        ann_p = SRC / ann
        assert test_img.exists() and temp_img.exists() and ann_p.exists(), line
        pairs.append({"id": stem, "test": test_img, "temp": temp_img, "ann": ann_p})
    return pairs


def parse_ann(p):
    boxes = []
    for line in p.read_text().splitlines():
        parts = [x for x in re.split(r"[ ,\t]+", line.strip()) if x]
        if not parts:
            continue
        x1, y1, x2, y2, t = map(int, parts[:5])
        assert 1 <= t <= 6, (p, line)
        boxes.append((x1, y1, x2, y2, t - 1))
    return boxes


def write(split, pair, use_template=False):
    (OUT / "images" / split).mkdir(parents=True, exist_ok=True)
    (OUT / "labels" / split).mkdir(parents=True, exist_ok=True)
    if use_template:
        dst = OUT / "images" / split / f"{pair['id']}_temp.jpg"
        shutil.copy2(pair["temp"], dst)
        return 0
    dst = OUT / "images" / split / f"{pair['id']}_test.jpg"
    shutil.copy2(pair["test"], dst)
    lines = []
    for x1, y1, x2, y2, c in parse_ann(pair["ann"]):
        x1, x2 = sorted((max(0, x1), min(W, x2)))
        y1, y2 = sorted((max(0, y1), min(H, y2)))
        cx, cy, bw, bh = (x1 + x2) / 2 / W, (y1 + y2) / 2 / H, (x2 - x1) / W, (y2 - y1) / H
        lines.append(f"{c} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")
    (OUT / "labels" / split / f"{pair['id']}_test.txt").write_text("\n".join(lines) + "\n")
    return len(lines)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    trainval = read_list("trainval.txt")
    test = read_list("test.txt")
    assert not ({p["id"] for p in trainval} & {p["id"] for p in test})
    rng = random.Random(SEED)
    idx = list(range(len(trainval)))
    rng.shuffle(idx)
    val = [trainval[i] for i in sorted(idx[:N_VAL])]
    train = [trainval[i] for i in sorted(idx[N_VAL:])]
    bg = rng.sample(train, N_BG)

    counts = {}
    for split, pairs in (("train", train), ("val", val), ("test", test)):
        n = sum(write(split, p) for p in pairs)
        counts[split] = {"images": len(pairs), "boxes": n}
    for p in bg:
        write("train", p, use_template=True)
    counts["train"]["background_templates"] = len(bg)

    # test-split templates for the image-level false-alarm check (not part of YOLO test set)
    (OUT / "test_templates").mkdir(parents=True, exist_ok=True)
    for p in test:
        shutil.copy2(p["temp"], OUT / "test_templates" / f"{p['id']}_temp.jpg")

    yaml = (
        f"path: {OUT.as_posix()}\ntrain: images/train\nval: images/val\ntest: images/test\n"
        "names:\n" + "".join(f"  {i}: {n}\n" for i, n in enumerate(NAMES))
    )
    (OUT / "deeppcb.yaml").write_text(yaml)
    manifest = {
        "seed": SEED,
        "counts": counts,
        "val_ids": [p["id"] for p in val],
        "background_template_ids": sorted(p["id"] for p in bg),
        "test_ids": [p["id"] for p in test],
    }
    (OUT / "split_manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
