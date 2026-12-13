"""Check that a resumed run starts from exactly the checkpoint weights (CPU, no training). usage: python src/test_resume.py <last.pt> <arm>"""
import sys, os, types, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_yolo as T
from ultralytics.nn.tasks import load_checkpoint
f, arm = sys.argv[1:3]; T.ARM = arm
w, ck = load_checkpoint(f); src = {k: v.clone() for k, v in (ck.get("ema") or ck["model"]).float().state_dict().items()}
tr = T.Trainer.__new__(T.Trainer); tr.data = {"nc": 1, "names": {0: "nodule"}, "channels": T.FE.n_channels(arm)}
tr.set_model_names_for_load = lambda m: m
new = T.Trainer.get_model(tr, cfg=w.yaml, weights=ck.get("ema") or ck["model"], verbose=False).state_dict()
bad = [k for k in src if k not in new or not torch.equal(src[k], new[k].float())]
print("epoch", ck["epoch"], "tensors", len(src), "new", len(new), "different:", len(bad), bad[:8])
sys.exit(bool(bad) or set(src) != set(new))
