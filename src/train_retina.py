"""Bài 15 non-YOLO detector (protocol Amendment 1): MONAI RetinaNet 3D (ResNet-50 + FPN, anchors and matcher as in the MONAI
LUNA16 detection tutorial), trained from scratch on the same LIDC training scans; arms A0 (lung window, 1 channel) and A1
(8-window bank + learnable 1x1x1 adapter initialised at 1/8 = lung window). Voxel grid: native in-plane x 1 mm z.
Boxes: reference nodules (>= 3 readers, >= 3 mm), centre from reader centroids, cube side = mean diameter.
usage: ~/paper_fm/venv/bin/python src/train_retina.py train <arm> <seed> <iters> [patch_r patch_z batch]
       ~/paper_fm/venv/bin/python src/train_retina.py smoke <arm>         (memory/timing only, no weights kept)
       ~/paper_fm/venv/bin/python src/train_retina.py detect <arm> <seed> <lidc_val|lidc_test|nlst501>
Runs in ~/paper_fm/venv (torch + monai 1.6.0)."""
import os, sys, json, time, numpy as np, pandas as pd, torch, torch.nn as nn
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontend as FE
from monai.apps.detection.networks.retinanet_detector import RetinaNetDetector
from monai.apps.detection.networks.retinanet_network import RetinaNet, resnet_fpn_feature_extractor
from monai.apps.detection.utils.anchor_utils import AnchorGeneratorWithAnchorShape
from monai.networks.nets import resnet

H = os.path.expanduser("~/paper15"); D = "/media/smart/Data745/paper15"; P13 = os.path.expanduser("~/paper13/data")


class AdaptedFE(nn.Module):
    def __init__(self, fe, arm):
        super().__init__(); self.fe = fe; self.arm = arm; self.out_channels = fe.out_channels
        if arm == "A1": self.w = nn.Parameter(torch.full((FE.K,), 1.0 / FE.K)); self.b = nn.Parameter(torch.zeros(1))

    def forward(self, x):
        if self.arm == "A1": x = (x * self.w.view(1, -1, 1, 1, 1).to(x.dtype)).sum(1, keepdim=True) + self.b.to(x.dtype)
        return self.fe(x)


def encode(hu, arm):  # hu (R, C, Z) int16 -> (C, R, C, Z) float32 in [0, 1]
    h = torch.as_tensor(np.asarray(hu, dtype=np.float32))
    if arm == "A0": return ((h + 1000.0) / 1400.0).clamp(0, 1)[None]
    return torch.stack([((h - lo) / (hi - lo)).clamp(0, 1) for lo, hi in FE.BANK], 0)


def build(arm):
    anchors = AnchorGeneratorWithAnchorShape(feature_map_scales=[1, 2, 4], base_anchor_shapes=[[6, 8, 4], [8, 6, 5], [10, 10, 6]])
    bb = resnet.ResNet(block=resnet.ResNetBottleneck, layers=[3, 4, 6, 3], block_inplanes=resnet.get_inplanes(), n_input_channels=1,
                       conv1_t_stride=[2, 2, 1], conv1_t_size=[7, 7, 7])
    fe = AdaptedFE(resnet_fpn_feature_extractor(bb, 3, False, [1, 2], None), arm)
    net = RetinaNet(spatial_dims=3, num_classes=1, num_anchors=anchors.num_anchors_per_location()[0], feature_extractor=fe,
                    size_divisible=[16, 16, 8])
    det = RetinaNetDetector(network=net, anchor_generator=anchors, debug=False)
    det.set_atss_matcher(num_candidates=4, center_in_gt=False)
    det.set_hard_negative_sampler(batch_size_per_image=64, positive_fraction=0.3, pool_size=20, min_neg=16)
    det.set_target_keys(box_key="boxes", label_key="labels")
    det.set_box_selector_parameters(score_thresh=0.01, topk_candidates_per_level=1000, nms_thresh=0.22, detections_per_img=300)
    return det


def nodules(split):
    N = pd.read_csv(f"{P13}/meta/nodules.csv"); S = pd.read_csv(f"{P13}/meta/scans.csv").set_index("scan")
    N = N[N.ref & (N.split == split)].copy(); N["zi"] = N.z_mm - N.scan.map(S.z0)
    return N, S[S.split == split]


class Patches(torch.utils.data.Dataset):
    def __init__(self, arm, pr, pz, n, seed, start=0):
        self.start = start; self.arm, self.pr, self.pz, self.n = arm, pr, pz, n; self.N, S = nodules("train"); self.scans = list(S.index)
        self.g = {s: g for s, g in self.N.groupby("scan")}; self.seed = seed

    def __len__(self): return self.n - self.start

    def __getitem__(self, i):
        rng = np.random.default_rng(self.seed * 10_000_000 + i + self.start)  # start > 0 after a resume: same patch order
        if rng.random() < 0.5 and len(self.N):  # positive patch: a random reference nodule inside, jittered
            r = self.N.iloc[rng.integers(len(self.N))]; sid = r.scan; c = np.array([r.row, r.col, r.zi])
            c = c + rng.uniform(-0.3, 0.3, 3) * np.array([self.pr, self.pr, self.pz])
        else:
            sid = self.scans[rng.integers(len(self.scans))]; c = None
        v = np.load(f"{D}/vol_npy/{sid}.npy", mmap_mode="r"); R, C, Z = v.shape
        if c is None: c = np.array([rng.uniform(0, R), rng.uniform(0, C), rng.uniform(0, Z)])
        size = np.array([self.pr, self.pr, self.pz]); lo = np.clip(np.round(c - size / 2).astype(int), 0, np.maximum(np.array([R, C, Z]) - size, 0))
        sl = tuple(slice(l, l + s) for l, s in zip(lo, size))
        hu = np.full(size, -1024, np.int16); part = v[sl]; hu[: part.shape[0], : part.shape[1], : part.shape[2]] = part
        boxes = []
        for _, n in self.g.get(sid, pd.DataFrame()).iterrows():
            rr = n.diameter / 2 / n.spacing; rz = n.diameter / 2; ctr = np.array([n.row, n.col, n.zi]) - lo
            if np.all(ctr >= 0) and np.all(ctr < size):
                boxes.append(np.clip([ctr[0] - rr, ctr[1] - rr, ctr[2] - rz, ctr[0] + rr, ctr[1] + rr, ctr[2] + rz], 0, np.r_[size, size]))
        x = encode(hu, self.arm); b = torch.tensor(np.array(boxes, np.float32).reshape(-1, 6))
        for ax in range(3):  # random flips
            if rng.random() < 0.5:
                x = x.flip(ax + 1); L = size[ax]; b[:, [ax, ax + 3]] = L - b[:, [ax + 3, ax]]
        return x, {"boxes": b, "labels": torch.zeros(len(b), dtype=torch.long)}


def train(arm, seed, iters, pr=128, pz=64, batch=4, smoke=False):
    torch.manual_seed(seed); np.random.seed(seed)
    det = build(arm).cuda(); det.train()
    name = f"{arm}_retina_s{seed}"; out = f"{H}/runs/{name}"; last = f"{out}/last.pt"; it0 = 0; log = []; t_prev = 0.0; ck = None
    if not smoke:
        os.makedirs(out, exist_ok=True)
        if os.path.exists(last): ck = torch.load(last, map_location="cpu", weights_only=False); it0 = ck["it"]
    ds = Patches(arm, pr, pz, iters * batch, seed, it0 * batch)
    dl = torch.utils.data.DataLoader(ds, batch_size=batch, shuffle=False, num_workers=6, collate_fn=lambda z: tuple(zip(*z)), persistent_workers=True)
    opt = torch.optim.SGD(det.network.parameters(), lr=1e-2, momentum=0.9, weight_decay=3e-5, nesterov=True)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=1e-2, total_steps=iters, pct_start=0.05)
    scaler = torch.amp.GradScaler()
    if ck:
        assert ck["cfg"] == [iters, pr, pz, batch], "settings differ from the checkpoint"
        det.network.load_state_dict(ck["net"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"]); scaler.load_state_dict(ck["scaler"])
        log = ck["log"]; t_prev = ck["t"]; print("resumed at iteration", it0, flush=True); del ck
    t0 = time.time() - t_prev; torch.cuda.reset_peak_memory_stats()
    for it, (xs, ts) in enumerate(dl, it0):
        xs = [x.cuda(non_blocking=True) for x in xs]; ts = [{k: v.cuda() for k, v in t.items()} for t in ts]
        with torch.autocast("cuda", dtype=torch.float16):
            L = det(xs, ts); loss = L[det.cls_key] + L[det.box_reg_key]
        opt.zero_grad(set_to_none=True); scaler.scale(loss).backward(); scaler.step(opt); scaler.update(); sched.step()
        if it % 100 == 0 or smoke:
            log.append(dict(it=it, loss=float(loss), cls=float(L[det.cls_key]), box=float(L[det.box_reg_key]), s=round(time.time() - t0, 1)))
            print(log[-1], flush=True)
        if smoke and it >= 30:
            print(json.dumps(dict(peak_gb=round(torch.cuda.max_memory_allocated() / 2**30, 2), s_per_it=round((time.time() - t0) / (it + 1), 3)))); return
        if not smoke and (it + 1) % 1000 == 0:
            torch.save(dict(net=det.network.state_dict(), opt=opt.state_dict(), sched=sched.state_dict(), scaler=scaler.state_dict(), it=it + 1,
                            t=time.time() - t0, log=log, cfg=[iters, pr, pz, batch]), last + ".tmp"); os.replace(last + ".tmp", last)
    torch.save(det.network.state_dict(), f"{out}/final.pt")
    json.dump(dict(arm=arm, seed=seed, iters=iters, patch=[pr, pr, pz], batch=batch, train_s=round(time.time() - t0), log=log), open(f"{out}/run_info.json", "w"), indent=1)


def detect(arm, seed, set_, limit=0):
    det = build(arm); name = f"{arm}_retina_s{seed}"
    det.network.load_state_dict(torch.load(f"{H}/runs/{name}/final.pt", map_location="cpu")); det = det.cuda().eval()
    det.set_sliding_window_inferer(roi_size=[256, 256, 128], sw_batch_size=1, overlap=0.25, mode="constant", padding_mode="constant",
                                   cval=0.0, sw_device="cuda", device="cpu", progress=False, cache_roi_weight_map=True)
    if set_.startswith("lidc"):
        S = pd.read_csv(f"{P13}/meta/scans.csv"); S = S[S.split == set_.split("_")[1]]; items = [(r.scan, f"{D}/vol/{r.scan}.npz") for r in S.itertuples()]
    else:
        S = pd.read_csv(f"{P13}/meta/nlst501_scans.csv"); S = S[S.ok]; items = [(r.series, f"{D}/vol_nlst501/{r.series}.npz") for r in S.itertuples()]
    rows = []; items = items[: limit or None]
    for si, (sid, f) in enumerate(items):
        z = np.load(f); x = encode(z["vol"], arm); sp = float(z["spacing"]); z0 = float(z["z0"])
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
            o = det([x], use_inferer=True)[0]
        b = o[det.target_box_key].float().cpu().numpy(); s = o[det.pred_score_key].float().cpu().numpy()
        for bb, sc in zip(b, s):
            c = (bb[:3] + bb[3:]) / 2
            rows.append(dict(row=c[0], col=c[1], zi=c[2], score=sc, n_slices=bb[5] - bb[2], r_px=max(bb[3] - bb[0], bb[4] - bb[1]) / 2,
                             scan=sid, z_mm=z0 + c[2], spacing=sp))
        if si % 20 == 0: print(si, "/", len(items), flush=True)
    os.makedirs(f"{H}/data/cand", exist_ok=True); pd.DataFrame(rows).to_csv(f"{H}/data/cand/{name}_{set_}.csv", index=False)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "smoke": train(a[1], 0, 40, *(int(v) for v in a[2:5]), smoke=True) if len(a) > 2 else train(a[1], 0, 40, smoke=True)
    elif a[0] == "train": train(a[1], int(a[2]), int(a[3]), *(int(v) for v in a[4:7]))
    else: detect(a[1], int(a[2]), a[3], int(a[4]) if len(a) > 4 else 0)
