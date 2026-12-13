"""Bài 15 data preparation (protocol v1 section 3-4): the same scans, split, slices and boxes as the earlier detector study,
but stored in HU (int16) so that every arm builds its own intensity encoding on the fly.
- LIDC: for each training/validation image of the earlier study (same file names = same scan and 1-mm slice), a 3-slice HU stack
  (z-2, z, z+2 mm) -> D/stacks/<split>/<name>.npy (int16, 3 x H x W); validation and test scans -> D/vol/<series>.npz (int16 1-mm volume).
- NLST501: every series used before -> D/vol_nlst501/<series>.npz (int16 1-mm volume, same resampling as before).
Resampling is identical to the earlier study (linear along z to a 1-mm grid starting at the first slice).
usage: [NSHARD=n SHARD=i] ~/paper_fm/venv/bin/python src/prep_hu.py lidc|nlst  (files already written are skipped)"""
import os, sys, glob, numpy as np, pandas as pd
D = "/media/smart/Data745/paper15"; P13 = os.path.expanduser("~/paper13/data")


def resample(v, zs):  # v (..., nz) float32 along last axis, zs sorted slice positions -> 1-mm grid
    z1 = np.arange(zs[0], zs[-1] + 1e-6, 1.0); idx = np.interp(z1, zs, np.arange(len(zs)))
    lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, len(zs) - 1); w = idx - lo
    return v[..., lo] * (1 - w) + v[..., hi] * w, z1


def to16(a): return np.clip(np.round(a), -1024, 3071).astype(np.int16)


def lidc():
    np.int = int; np.float = float; np.bool = bool
    import configparser; configparser.SafeConfigParser = configparser.ConfigParser
    import pylidc as pl
    sys.modules["pylidc.Scan"]._get_dicom_file_path_from_config_file = lambda: os.path.expanduser("~/lung-cancer/lidc_idri")
    S = pd.read_csv(f"{P13}/meta/scans.csv"); split = dict(zip(S.scan, S.split))
    imgs = {}
    for sp in ("train", "val"):
        for f in os.listdir(f"{P13}/yolo/images/{sp}"):
            n = f[:-4]; imgs.setdefault(n.rsplit("_", 1)[0], []).append((sp, n, int(n.rsplit("_", 1)[1])))
    for d in ("stacks/train", "stacks/val", "vol"): os.makedirs(f"{D}/{d}", exist_ok=True)
    scans = [s for s in pl.query(pl.Scan).all() if s.series_instance_uid in split]
    NS, SH = int(os.environ.get("NSHARD", "1")), int(os.environ.get("SHARD", "0")); scans = scans[SH::NS]
    for si, s in enumerate(scans):
        sid = s.series_instance_uid; key = f"{s.patient_id}_{sid[-8:]}"; sp_ = split[sid]
        todo = [x for x in imgs.get(key, []) if not os.path.exists(f"{D}/stacks/{x[0]}/{x[1]}.npy")]
        need_vol = (sp_ in ("val", "test") or os.environ.get("VOLALL") == "1") and not os.path.exists(f"{D}/vol/{sid}.npz")
        if not todo and not need_vol: continue
        v = s.to_volume(verbose=False).astype(np.float32); zs = np.asarray(s.slice_zvals, float); o = np.argsort(zs)
        vol, z1 = resample(v[:, :, o], zs[o]); del v
        for sp, n, z in todo:
            st = np.stack([vol[:, :, int(np.clip(z + k, 0, vol.shape[2] - 1))] for k in (-2, 0, 2)], 0)
            np.save(f"{D}/stacks/{sp}/{n}.tmp.npy", to16(st)); os.replace(f"{D}/stacks/{sp}/{n}.tmp.npy", f"{D}/stacks/{sp}/{n}.npy")
        if need_vol: np.savez_compressed(f"{D}/vol/{sid}.npz", vol=to16(vol), z0=z1[0], spacing=float(s.pixel_spacing))
        if si % 25 == 0: print(si, "/", len(scans), flush=True)


def volume16(s):
    """Same values as to16(resample(...)), one output slice at a time: the float64 copy of a whole scan made the training job stall."""
    v = s.to_volume(verbose=False); v = v if v.dtype == np.int16 else v.astype(np.float32)
    zs = np.asarray(s.slice_zvals, float); o = np.argsort(zs); z = zs[o]
    z1 = np.arange(z[0], z[-1] + 1e-6, 1.0); idx = np.interp(z1, z, np.arange(len(z)))
    out = np.empty(v.shape[:2] + (len(z1),), np.int16)
    for k, t in enumerate(idx):
        lo = int(np.floor(t)); hi = min(lo + 1, len(z) - 1); w = t - lo
        out[:, :, k] = to16(v[:, :, o[lo]].astype(np.float32) * (1 - w) + v[:, :, o[hi]].astype(np.float32) * w)
    return out


def drop_cache(files):  # these files are not read again soon: leave the page cache to the training images
    for f in files:
        fd = os.open(f, os.O_RDONLY); os.fsync(fd); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)


def lidc_npy():  # RetinaNet 3D: every LIDC scan as an uncompressed int16 .npy (row, col, z 1-mm) for memory-mapped patch sampling
    np.int = int; np.float = float; np.bool = bool
    import configparser; configparser.SafeConfigParser = configparser.ConfigParser
    import pylidc as pl
    sys.modules["pylidc.Scan"]._get_dicom_file_path_from_config_file = lambda: os.path.expanduser("~/lung-cancer/lidc_idri")
    S = pd.read_csv(f"{P13}/meta/scans.csv"); keep = set(S.scan); os.makedirs(f"{D}/vol_npy", exist_ok=True)
    scans = [s for s in pl.query(pl.Scan).all() if s.series_instance_uid in keep]
    scans = scans[int(os.environ.get("SHARD", "0"))::int(os.environ.get("NSHARD", "1"))]
    for si, s in enumerate(scans):
        out = f"{D}/vol_npy/{s.series_instance_uid}.npy"
        if os.path.exists(out): continue
        vol = volume16(s); tmp = out[:-4] + ".tmp.npy"; np.save(tmp, vol); del vol
        drop_cache([tmp] + glob.glob(s.get_path_to_dicom_files() + "/*.dcm")); os.replace(tmp, out)
        if si % 25 == 0: print(si, "/", len(scans), flush=True)


def nlst():
    import SimpleITK as sitk
    VOL = "/media/smart/USB_SSD/nlst/volumes"; os.makedirs(f"{D}/vol_nlst501", exist_ok=True)
    ser = sorted(os.path.basename(f)[:-4] for f in glob.glob(f"{P13}/vol_nlst501/*.npz"))
    ser = ser[int(os.environ.get("SHARD", "0"))::int(os.environ.get("NSHARD", "1"))]
    for i, series in enumerate(ser):
        out = f"{D}/vol_nlst501/{series}.npz"
        if os.path.exists(out): continue
        img = sitk.ReadImage(f"{VOL}/{series}.nii.gz"); a = sitk.GetArrayFromImage(img).astype(np.float32)  # (z, row, col)
        zs = np.array([img.TransformIndexToPhysicalPoint([0, 0, k])[2] for k in range(a.shape[0])]); o = np.argsort(zs)
        vol, z1 = resample(np.moveaxis(a[o], 0, -1), zs[o])  # (row, col, z1)
        np.savez_compressed(out, vol=to16(vol), z0=z1[0], spacing=float(img.GetSpacing()[0]))
        if i % 25 == 0: print(i, "/", len(ser), flush=True)


if __name__ == "__main__":
    {"lidc": lidc, "lidc_npy": lidc_npy, "nlst": nlst}[sys.argv[1]]()
