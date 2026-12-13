"""Integrity check of the bài 15 HU data (after an abrupt machine stop): opens every file; lists unreadable ones. Deletes nothing."""
import os, glob, numpy as np
from concurrent.futures import ThreadPoolExecutor
D = "/media/smart/Data745/paper15"
def npy(f):
    try:
        a = np.load(f, mmap_mode="r"); ok = a.dtype == np.int16 and a.ndim == 3 and (("stacks" not in f) or a.shape[0] == 3)
        ok = ok and a[..., -1].min() >= -1024 and (a[:, :, ::40] if "vol_npy" in f else a).any()
        return None if ok else f
    except Exception as e: return f"{f} {e!r}"[:200]
def npz(f):
    try:
        z = np.load(f); v = z["vol"]; float(z["z0"]); float(z["spacing"]); return None if v.dtype == np.int16 and v.ndim == 3 and v.any() else f
    except Exception as e: return f"{f} {e!r}"[:200]
for name, pat, fn, w in (("stacks", "stacks/*/*.npy", npy, 8), ("vol_npy", "vol_npy/*.npy", npy, 4), ("vol", "vol/*.npz", npz, 1), ("vol_nlst501", "vol_nlst501/*.npz", npz, 1)):
    fs = sorted(glob.glob(f"{D}/{pat}"))
    with ThreadPoolExecutor(w) as ex: bad = [b for b in ex.map(fn, fs) if b]
    print(name, len(fs), "bad", len(bad), bad[:10], flush=True)
