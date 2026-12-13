"""Bài 15 YOLO training (protocol v1 section 5 + Amendment 1): one arm x version x seed, the earlier recipe, HSV augmentation off.
The images and labels of the earlier study are reused by name; pixels come from the HU stacks and are encoded per arm on the fly.
usage: ~/paper13/venv/bin/python src/train_yolo.py <arm A0|A1|A2|A3> <version 11n|26n> <seed> [epochs]"""
import os, sys, json, time
from pathlib import Path
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontend as FE
from ultralytics import YOLO
from ultralytics.data import dataset as udata
from ultralytics.models.yolo.detect import DetectionTrainer
from ultralytics.nn.tasks import DetectionModel

H = os.path.expanduser("~/paper15"); P13 = os.path.expanduser("~/paper13/data/yolo"); ST = "/media/smart/Data745/paper15/stacks"
WEIGHTS = {"11n": "yolo11n.pt", "26n": "yolo26n.pt"}
ARM = os.environ.get("P15_ARM", "A0")


def _load_source(self, i):  # replaces PNG decoding: raw int16 HU stack (H, W, 3) of the same image name; this is what the mosaic buffer keeps
    f = Path(self.im_files[i]); st = np.load(f"{ST}/{f.parent.name}/{f.stem}.npy")
    assert st.shape == (3, 512, 512), (f.stem, st.shape)  # = imgsz, so load_image never resizes
    return st.transpose(1, 2, 0)


_load_image = udata.YOLODataset.load_image


def load_image(self, *a, **k):  # encode for the arm only when an image is used: buffer is 4x smaller than with 24-channel images
    im, hw0, hw = _load_image(self, *a, **k); return FE.encode(im.transpose(2, 0, 1), ARM), hw0, hw


udata.YOLODataset._load_source = _load_source
udata.YOLODataset.load_image = load_image


class Trainer(DetectionTrainer):
    def get_dataloader(self, dataset_path, batch_size=16, rank=0, mode="train"):  # few validation workers: 64 x 24-channel batches are ~400 MB each
        w = self.args.workers
        if mode != "train": self.args.workers = 1  # ultralytics doubles it
        try: return super().get_dataloader(dataset_path, batch_size, rank, mode)
        finally: self.args.workers = w

    def get_model(self, cfg=None, weights=None, verbose=True):
        m = self.set_model_names_for_load(DetectionModel(cfg, nc=self.data["nc"], ch=3, verbose=False))
        resumed = weights is not None and isinstance(weights.model[0], FE.FrontEnd)  # checkpoint of this study: layer 0 is already wrapped
        if weights and not resumed: m.load(weights)
        m.model[0] = FE.FrontEnd(m.model[0], ARM); m.yaml["channels"] = FE.n_channels(ARM)
        if resumed:  # wrap first, then load, so that layer 0 is restored too (found 13/12: the old order reset it)
            m.load(weights); a, b = m.state_dict(), weights.float().state_dict()
            assert a.keys() == b.keys() and all(a[k].equal(b[k]) for k in b), "resume did not restore every tensor"
        return m


def main(arm, ver, seed, epochs=100):
    global ARM; ARM = arm; os.environ["P15_ARM"] = arm
    os.makedirs(f"{H}/weights", exist_ok=True); os.chdir(f"{H}/weights")
    data = f"{H}/runs/data_{arm}.yaml"; os.makedirs(f"{H}/runs", exist_ok=True)
    open(data, "w").write(f"path: {P13}\ntrain: images/train\nval: images/val\nchannels: {FE.n_channels(arm)}\nnames:\n  0: nodule\n")
    name = f"{arm}_{ver}_s{seed}"; t0 = time.time(); last = f"{H}/runs/{name}/weights/last.pt"
    if os.path.exists(last):
        YOLO(last).train(resume=True, trainer=Trainer)
    else:
        YOLO(WEIGHTS[ver]).train(data=data, trainer=Trainer, epochs=epochs, imgsz=512, batch=32, seed=seed, deterministic=True, patience=30,
                                 workers=4, hsv_h=0.0, hsv_s=0.0, hsv_v=0.0, project=f"{H}/runs", name=name, exist_ok=True, plots=False,
                                 verbose=False)
    json.dump(dict(arm=arm, version=ver, seed=seed, epochs=epochs, train_s=round(time.time() - t0)), open(f"{H}/runs/{name}/run_info.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 100)
