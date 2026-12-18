"""Bài 15 descriptive model facts for src/analysis.py (protocol v1 section 7, Descriptive + secondary 7). CPU only; no GPU timing.
  yolo   (run with ~/paper13/venv, has ultralytics): parameters (total, adapter), GFLOPs of one 512 x 512 forward pass (2 x MACs,
          torch FlopCounterMode on CPU), and the learned A1 adapter weights (8 weights + bias) of every runs/A*_<ver>_s*/weights/best.pt
          (the EMA weights, as used for inference).
  retina (run with ~/paper_fm/venv, has monai): parameters of runs/A*_retina_s0/final.pt, GFLOPs of the RetinaNet network forward pass on one
          training patch (128 x 128 x 64; whole-volume sliding-window cost depends on scan size and is not reported), learned A1 adapter weights.
Writes results/model_desc_<mode>.json. usage: CUDA_VISIBLE_DEVICES="" <venv>/bin/python src/model_desc.py yolo|retina [run ...]"""
import os, sys, glob, json, torch
os.environ["CUDA_VISIBLE_DEVICES"] = ""
H = os.path.expanduser("~/paper15"); sys.path.insert(0, f"{H}/src")
from torch.utils.flop_counter import FlopCounterMode
torch.set_num_threads(4)


def flops(model, x):
    with torch.no_grad(), FlopCounterMode(display=False) as fc: model(x)
    return fc.get_total_flops() / 1e9


def yolo(only=None):
    import frontend as FE
    out = {}
    for f in sorted(glob.glob(f"{H}/runs/A*_*_s*/weights/best.pt")):
        run = f.split("/")[-3]
        if "retina" in run or (only and run not in only): continue
        ck = torch.load(f, map_location="cpu", weights_only=False); m = (ck.get("ema") or ck["model"]).float().eval()
        ad = m.model[0].adapter; arm = run.split("_")[0]
        r = dict(params_total=int(sum(p.numel() for p in m.parameters())),
                 params_adapter_trainable=int(sum(p.numel() for p in ad.parameters())))
        r["gflops_512"] = flops(m, torch.zeros(1, FE.n_channels(arm), 512, 512))
        if arm == "A1": r["a1_w"] = ad.w.detach().float().tolist(); r["a1_b"] = float(ad.b.detach().float())
        out[run] = r; print(run, {k: v for k, v in r.items() if k not in ("a1_w",)}, flush=True)
        del ck, m
    return out


def retina(only=None):
    import train_retina as TR
    out = {}
    for f in sorted(glob.glob(f"{H}/runs/A*_retina_s*/final.pt")):
        run = f.split("/")[-2]; arm = run.split("_")[0]
        if only and run not in only: continue
        sd = torch.load(f, map_location="cpu", weights_only=True); det = TR.build(arm); det.network.load_state_dict(sd); net = det.network.eval()
        fe = net.feature_extractor
        r = dict(params_total=int(sum(p.numel() for p in net.parameters())), params_adapter_trainable=9 if arm == "A1" else 0,
                 gflops_patch_128x128x64=flops(net, torch.zeros(1, 1 if arm == "A0" else 8, 128, 128, 64)))
        if arm == "A1": r["a1_w"] = fe.w.detach().float().tolist(); r["a1_b"] = float(fe.b.detach().float())
        out[run] = r; print(run, {k: v for k, v in r.items() if k not in ("a1_w",)}, flush=True)
        del sd, det, net
    return out


if __name__ == "__main__":
    mode = sys.argv[1]; only = set(sys.argv[2:]) or None  # optional run names: only runs whose detection is finished
    res = yolo(only) if mode == "yolo" else retina(only)
    json.dump(res, open(f"{H}/results/model_desc_{mode}.json", "w"), indent=1)
