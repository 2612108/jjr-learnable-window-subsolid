"""Bài 15 descriptive endpoint (protocol v1 section 7): inference time per scan, one controlled run on the same GPU.
Same 20 NLST501 scans for every model (fixed seed), after 2 warm-up scans per model. Timed span: loaded int16 HU volume in RAM ->
final 3D candidates (encoding, network, box decoding, 3D linking / box selection), bracketed by torch.cuda.synchronize().
The per-scan code is copied from src/detect.py (YOLO) and src/train_retina.py detect() (RetinaNet), without file output.
usage: ~/paper13/venv/bin/python src/timing.py yolo      (YOLO11n A0-A3 s0, YOLO26n A0-A1 s0)
       ~/paper_fm/venv/bin/python src/timing.py retina   (RetinaNet A0-A1 s0)
       ~/paper_fm/venv/bin/python src/timing.py merge    -> results/timing.json"""
import os, sys, json, time, subprocess, platform
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
H = os.path.expanduser("~/paper15"); TMP = f"{H}/results/timing_parts"
SEED, N_WARM, N_TIME = 15, 2, 20


def pick_scans():
    import pandas as pd
    S = pd.read_csv(os.path.expanduser("~/paper13/data/meta/nlst501_scans.csv")); S = S[S.ok]
    sel = S.series.sample(n=N_WARM + N_TIME, random_state=SEED).tolist()
    return [(s, f"/media/smart/Data745/paper15/vol_nlst501/{s}.npz") for s in sel]


def load(f):
    z = np.load(f); return np.ascontiguousarray(z["vol"]), float(z["z0"]), float(z["spacing"])


def env(torch):
    q = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    smi = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout
    cv = smi.split("CUDA Version:")[1].split()[0] if "CUDA Version:" in smi else None
    cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.processor())
    return dict(gpu=q.split(", ")[0], driver=q.split(", ")[1], gpu_mem=q.split(", ")[2], cuda_driver_api=cv, cuda_torch=torch.version.cuda,
                cudnn=torch.backends.cudnn.version(), torch=torch.__version__, cpu=cpu, python=platform.python_version())


def summarize(ts):
    t = np.array(ts); q1, med, q3 = np.percentile(t, [25, 50, 75])
    return dict(median_s=round(float(med), 3), q1_s=round(float(q1), 3), q3_s=round(float(q3), 3), mean_s=round(float(t.mean()), 3),
                min_s=round(float(t.min()), 3), max_s=round(float(t.max()), 3), per_scan_s=[round(float(x), 3) for x in t])


def run_yolo():
    import torch, pandas as pd, ultralytics
    import frontend as FE
    import importlib.util as _iu
    _s = _iu.spec_from_file_location("p13detect", os.path.expanduser("~/paper13/src/detect.py")); _m = _iu.module_from_spec(_s); _s.loader.exec_module(_m)
    link = _m.link
    from ultralytics import YOLO
    scans = pick_scans(); vols = {}
    out = dict(env=env(torch) | dict(ultralytics=ultralytics.__version__), scans=[s for s, _ in scans], models={})
    for run in ["A0_11n_s0", "A1_11n_s0", "A2_11n_s0", "A3_11n_s0", "A0_26n_s0", "A1_26n_s0"]:
        arm = run.split("_")[0]; m = YOLO(f"{H}/runs/{run}/weights/best.pt")
        ref = pd.read_csv(f"{H}/data/cand/{run}_nlst501.csv").groupby("scan").size()
        ts, ns, nref, nslc = [], [], [], []
        for si, (sid, f) in enumerate(scans):
            if sid not in vols: vols[sid] = load(f)
            vol, z0, sp = vols[sid]
            torch.cuda.synchronize(); t0 = time.perf_counter()
            Z = vol.shape[2]; boxes = []                                       # ---- copied from src/detect.py ----
            for b0 in range(0, Z, 32):
                zz = list(range(b0, min(Z, b0 + 32)))
                ims = [FE.encode(np.stack([vol[:, :, int(np.clip(k + o, 0, Z - 1))] for o in (-2, 0, 2)], 0), arm) for k in zz]
                if ims[0].shape[2] == 3: ims = [im[:, :, ::-1].copy() for im in ims]
                res = m.predict(ims, imgsz=512, conf=0.01, iou=0.5, device="0", verbose=False)
                for k, r in zip(zz, res):
                    if r.boxes is None or len(r.boxes) == 0: continue
                    for (x1, y1, x2, y2), cf in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy()):
                        boxes.append([k, (y1 + y2) / 2, (x1 + x2) / 2, max(x2 - x1, y2 - y1) / 2, cf])
            cands = link(np.array(boxes), sp)                                  # ---- end copy ----
            torch.cuda.synchronize(); dt = time.perf_counter() - t0
            if si >= N_WARM: ts.append(dt); ns.append(len(cands)); nref.append(int(ref.get(sid, 0))); nslc.append(Z)
        out["models"][run] = summarize(ts) | dict(n_cand=ns, n_cand_in_csv=nref, n_slices=nslc, match_csv=bool(ns == nref))
        print(run, out["models"][run]["median_s"], "match", ns == nref, flush=True); del m; torch.cuda.empty_cache()
    json.dump(out, open(f"{TMP}/yolo.json", "w"), indent=1)


def run_retina():
    import torch, pandas as pd, monai
    import train_retina as TR
    scans = pick_scans(); vols = {}
    out = dict(env=env(torch) | dict(monai=monai.__version__), scans=[s for s, _ in scans], models={})
    for arm in ["A0", "A1"]:
        name = f"{arm}_retina_s0"; det = TR.build(arm)
        det.network.load_state_dict(torch.load(f"{H}/runs/{name}/final.pt", map_location="cpu")); det = det.cuda().eval()
        det.set_sliding_window_inferer(roi_size=[256, 256, 128], sw_batch_size=1, overlap=0.25, mode="constant", padding_mode="constant",
                                       cval=0.0, sw_device="cuda", device="cpu", progress=False, cache_roi_weight_map=True)
        ref = pd.read_csv(f"{H}/data/cand/{name}_nlst501.csv").groupby("scan").size()
        ts, ns, nref, nslc = [], [], [], []
        for si, (sid, f) in enumerate(scans):
            if sid not in vols: vols[sid] = load(f)
            vol, z0, sp = vols[sid]
            torch.cuda.synchronize(); t0 = time.perf_counter()
            x = TR.encode(vol, arm)                                            # ---- copied from train_retina.detect() ----
            with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
                o = det([x], use_inferer=True)[0]
            b = o[det.target_box_key].float().cpu().numpy(); s = o[det.pred_score_key].float().cpu().numpy()  # ---- end copy ----
            torch.cuda.synchronize(); dt = time.perf_counter() - t0
            if si >= N_WARM: ts.append(dt); ns.append(len(b)); nref.append(int(ref.get(sid, 0))); nslc.append(vol.shape[2])
        out["models"][name] = summarize(ts) | dict(n_cand=ns, n_cand_in_csv=nref, n_slices=nslc, match_csv=bool(ns == nref))
        print(name, out["models"][name]["median_s"], "match", ns == nref, flush=True); del det; torch.cuda.empty_cache()
    json.dump(out, open(f"{TMP}/retina.json", "w"), indent=1)


def merge():
    Y = json.load(open(f"{TMP}/yolo.json")); R = json.load(open(f"{TMP}/retina.json")); assert Y["scans"] == R["scans"]
    out = dict(note=("Inference time per scan, one controlled run on one GPU, one job at a time. Same 20 NLST501 scans for every model "
                     f"(pandas sample, random_state={SEED}; first {N_WARM} of the draw used as warm-up and not timed). Timed span: loaded int16 HU "
                     "volume in RAM -> final 3D candidates, torch.cuda.synchronize() before and after; file loading excluded. YOLO: 2.5D slice "
                     "encoding + batched 2D prediction (batch 32, imgsz 512, conf 0.01) + 3D linking, as src/detect.py. RetinaNet: encoding + "
                     "sliding-window 3D inference (roi 256x256x128, overlap 0.25, fp16 autocast) + box selection, as train_retina.detect(). "
                     "n_cand vs n_cand_in_csv checks that the timed path reproduces the stored candidates."),
               warmup_scans=Y["scans"][:N_WARM], timed_scans=Y["scans"][N_WARM:], env_yolo=Y["env"], env_retina=R["env"],
               models=Y["models"] | R["models"])
    json.dump(out, open(f"{H}/results/timing.json", "w"), indent=1)
    for k, v in out["models"].items(): print(f"{k:14s} median {v['median_s']:.2f} s (IQR {v['q1_s']:.2f}-{v['q3_s']:.2f}) match {v['match_csv']}")


if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    {"yolo": run_yolo, "retina": run_retina, "merge": merge}[sys.argv[1]]()
