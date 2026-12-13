"""Bài 15 whole-volume inference (protocol v1 section 6): identical to the earlier study's detect step (2.5D z-2, z, z+2 mm;
conf >= 0.01; same 3D linking), but slices come from the HU volumes and are encoded for the run's arm.
Writes data/cand/<run>_<set>.csv (local, git-ignored). usage: ~/paper13/venv/bin/python src/detect.py <run e.g. A1_11n_s0> <lidc_val|lidc_test|nlst501>"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontend as FE
import importlib.util as _iu
_s = _iu.spec_from_file_location("p13detect", os.path.expanduser("~/paper13/src/detect.py")); _m = _iu.module_from_spec(_s); _s.loader.exec_module(_m)
link = _m.link  # earlier study's linking rule, unchanged

H = os.path.expanduser("~/paper15"); D = "/media/smart/Data745/paper15"; P13 = os.path.expanduser("~/paper13/data")


def scans_for(set_):
    if set_.startswith("lidc"):
        S = pd.read_csv(f"{P13}/meta/scans.csv"); S = S[S.split == set_.split("_")[1]]
        return [(r.scan, f"{D}/vol/{r.scan}.npz") for r in S.itertuples()]
    S = pd.read_csv(f"{P13}/meta/nlst501_scans.csv"); S = S[S.ok]
    return [(r.series, f"{D}/vol_nlst501/{r.series}.npz") for r in S.itertuples()]


def main(run, set_, limit=0):
    from ultralytics import YOLO
    arm = run.split("_")[0]; m = YOLO(f"{H}/runs/{run}/weights/best.pt")
    os.makedirs(f"{H}/data/cand", exist_ok=True); out = f"{H}/data/cand/{run}_{set_}.csv"; rows = []
    scans = scans_for(set_)[: limit or None]
    for si, (sid, f) in enumerate(scans):
        z = np.load(f); vol = z["vol"]; z0 = float(z["z0"]); sp = float(z["spacing"]); Z = vol.shape[2]; boxes = []
        for b0 in range(0, Z, 32):
            zz = list(range(b0, min(Z, b0 + 32)))
            ims = [FE.encode(np.stack([vol[:, :, int(np.clip(k + o, 0, Z - 1))] for o in (-2, 0, 2)], 0), arm) for k in zz]
            if ims[0].shape[2] == 3: ims = [im[:, :, ::-1].copy() for im in ims]  # 3-channel input is flipped BGR->RGB by ultralytics
            res = m.predict(ims, imgsz=512, conf=0.01, iou=0.5, device="0", verbose=False)
            for k, r in zip(zz, res):
                if r.boxes is None or len(r.boxes) == 0: continue
                for (x1, y1, x2, y2), cf in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy()):
                    boxes.append([k, (y1 + y2) / 2, (x1 + x2) / 2, max(x2 - x1, y2 - y1) / 2, cf])
        for c in link(np.array(boxes), sp):
            c.update(scan=sid, z_mm=z0 + c["zi"], spacing=sp); rows.append(c)
        if si % 20 == 0: print(si, "/", len(scans), flush=True)
    pd.DataFrame(rows).to_csv(out, index=False); print("wrote", out, len(rows), "candidates")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
