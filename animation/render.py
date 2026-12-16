"""One-command pipeline: rebuild scene -> render 3D frames -> composite overlays -> encode.

  python render.py                 full rebuild (keeps existing frames unless --clean)
  python render.py --clean         delete frames/ first (needed after any 3D change)
  python render.py --jobs 2        parallel Blender frame renderers (default 2)
  python render.py --no-stills     skip hero stills / close-ups
  python render.py --stills-only   only rebuild scene + stills / close-ups
  python render.py --encode-only   only composite + encode (frames must exist)
  python render.py --no-composite  skip the legacy overlay video (pcb_workflow.mp4)

Every full run also renders the HMI demo images (render_blender.py demo ->
build_demo_assets.py) and the clean staged walkthrough for the deck (encode_walk.py).

Env: BLENDER=path to blender.exe (default: Blender 4.0 install path).
Measured on i5-12600K + RX 9070 XT (EEVEE, 48 samples, 2 jobs): ~10 min for the 1051 3D
frames, ~5.5-6.5 min compositing + encoding, ~1-3 min stills; full -Clean run ~18-20 min.
"""
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as T  # noqa: E402

BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 4.0\blender.exe")
BLEND = os.path.join(HERE, "pcb_inspection.blend")
PY = sys.executable
LOGS = os.path.join(HERE, "logs")


def run(args, log=None):
    print(">", " ".join(os.path.basename(a) if i == 0 else a for i, a in enumerate(args)), flush=True)
    if log:
        with open(log, "w", encoding="utf-8", errors="replace") as fh:
            r = subprocess.run(args, cwd=HERE, stdout=fh, stderr=subprocess.STDOUT)
    else:
        r = subprocess.run(args, cwd=HERE)
    if r.returncode != 0:
        sys.exit(f"step failed: {args} (see {log})")


def blender(*a, log=None, blend=True):
    args = [BLENDER, "-b"] + ([BLEND] if blend else []) + list(a)
    run(args, log)


def main():
    argv = sys.argv[1:]
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 2
    os.makedirs(LOGS, exist_ok=True)
    t0 = time.time()
    stamps = {}
    if "--encode-only" not in argv:
        run([PY, "gen_textures.py", "pcb"])
        blender("-P", "scene_build.py", log=os.path.join(LOGS, "build.log"), blend=False)
        blender("-P", "render_blender.py", "--", "tops", log=os.path.join(LOGS, "tops.log"))
        run([PY, "gen_textures.py", "screens"])
        blender("-P", "render_blender.py", "--", "demo", log=os.path.join(LOGS, "demo.log"))
        run([PY, "build_demo_assets.py"])
        stamps["scene+tops"] = time.time() - t0
    if "--stills-only" in argv:
        blender("-P", "render_blender.py", "--", "stills", log=os.path.join(LOGS, "stills.log"))
        blender("-P", "render_blender.py", "--", "closeups", log=os.path.join(LOGS, "closeups.log"))
        print(f"done in {time.time() - t0:.0f}s")
        return
    if "--encode-only" not in argv:
        if "--clean" in argv and os.path.isdir(os.path.join(HERE, "frames")):
            shutil.rmtree(os.path.join(HERE, "frames"))
        blender("-P", "render_blender.py", "--", "anchors", log=os.path.join(LOGS, "anchors.log"))
        t1 = time.time()
        n = T.frame_of(T.T_3D_END)
        step = (n + jobs - 1) // jobs
        procs = []
        for j in range(jobs):
            a, b = 1 + j * step, min(n, (j + 1) * step)
            log = open(os.path.join(LOGS, f"frames_{j}.log"), "w", encoding="utf-8", errors="replace")
            procs.append(subprocess.Popen([BLENDER, "-b", BLEND, "-P", "render_blender.py", "--", "frames",
                                           str(a), str(b)], cwd=HERE, stdout=log, stderr=subprocess.STDOUT))
        while any(p.poll() is None for p in procs):
            done = len([f for f in os.listdir(os.path.join(HERE, "frames"))]) if os.path.isdir(
                os.path.join(HERE, "frames")) else 0
            print(f"  frames {done}/{n}  ({time.time() - t1:.0f}s)", flush=True)
            time.sleep(20)
        if any(p.returncode for p in procs):
            sys.exit("frame render failed (see logs/frames_*.log)")
        stamps["3d frames"] = time.time() - t1
    t2 = time.time()
    run([PY, "encode_walk.py"])
    if "--no-composite" not in argv:
        run([PY, "composite.py"])
    stamps["encode"] = time.time() - t2
    if "--no-stills" not in argv and "--encode-only" not in argv:
        t3 = time.time()
        blender("-P", "render_blender.py", "--", "stills", log=os.path.join(LOGS, "stills.log"))
        blender("-P", "render_blender.py", "--", "closeups", log=os.path.join(LOGS, "closeups.log"))
        stamps["stills"] = time.time() - t3
    for k, v in stamps.items():
        print(f"  {k:18s} {v / 60:5.1f} min")
    print(f"TOTAL {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
