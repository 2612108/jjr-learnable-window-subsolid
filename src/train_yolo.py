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


def _load_source(self, i):  # replaces PNG decoding: HU stack of the same image name, encoded for the arm
    f = Path(self.im_files[i]); split = f.parent.name
    return FE.encode(np.load(f"{ST}/{split}/{f.stem}.npy"), ARM)


udata.YOLODataset._load_source = _load_source


class Trainer(DetectionTrainer):
    def get_model(self, cfg=None, weights=None, verbose=True):
        m = self.set_model_names_for_load(DetectionModel(cfg, nc=self.data["nc"], ch=3, verbose=False))
        if weights: m.load(weights)
        m.model[0] = FE.FrontEnd(m.model[0], ARM); m.yaml["channels"] = FE.n_channels(ARM)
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
