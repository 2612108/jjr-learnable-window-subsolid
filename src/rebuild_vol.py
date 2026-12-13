"""Rebuild single LIDC HU volumes (D/vol/<series>.npz) after the machine stop of 13/12/2026; same values as prep_hu.lidc().
usage: ~/paper_fm/venv/bin/python src/rebuild_vol.py <series> [check]   (check: compare with the existing file, write nothing)"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import prep_hu as P
np.int = int; np.float = float; np.bool = bool
import configparser; configparser.SafeConfigParser = configparser.ConfigParser
import pylidc as pl
sys.modules["pylidc.Scan"]._get_dicom_file_path_from_config_file = lambda: os.path.expanduser("~/lung-cancer/lidc_idri")
sid = sys.argv[1]; s = pl.query(pl.Scan).filter(pl.Scan.series_instance_uid == sid).one(); f = f"{P.D}/vol/{sid}.npz"
new = dict(vol=P.volume16(s), z0=float(np.min(s.slice_zvals)), spacing=float(s.pixel_spacing))
if len(sys.argv) > 2:
    z = np.load(f); print("identical:", all(np.array_equal(z[k], new[k]) for k in new), new["vol"].shape)
else:
    assert not os.path.exists(f); np.savez_compressed(f[:-4] + ".tmp.npz", **new); os.replace(f[:-4] + ".tmp.npz", f); print("written", new["vol"].shape)
