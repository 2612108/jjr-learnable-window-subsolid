"""Full read of every RetinaNet volume (vol_npy): type, shape against scans.csv, HU range, no empty slice. One file at a time; cache released."""
import os, numpy as np, pandas as pd
D = "/media/smart/Data745/paper15/vol_npy"; S = pd.read_csv(os.path.expanduser("~/paper13/data/meta/scans.csv")); bad = []
for r in S.itertuples():
    f = f"{D}/{r.scan}.npy"
    try:
        v = np.load(f, mmap_mode="r"); ok = v.dtype == np.int16 and v.shape == (512, 512, r.n_slices_1mm)
        lo = 0; nz = np.zeros(v.shape[2], bool); zero_rows = 0
        for i in range(0, 512, 64): b = np.array(v[i:i + 64]); lo = min(lo, int(b.min())); nz |= b.any((0, 1)); zero_rows += int((b == 0).all((1, 2)).sum())
        if not ok or lo < -1024 or not nz.all() or zero_rows: bad.append((r.scan, v.shape, r.n_slices_1mm, lo, zero_rows))
        del v; fd = os.open(f, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
    except Exception as e: bad.append((r.scan, repr(e)[:80]))
print("volumes", len(S), "bad", len(bad), bad[:10])
