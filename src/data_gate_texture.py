"""Bài 15 data gate (13/12/2026, before any training): reader-median texture per NLST501 lesion -> results/nlst501_reader_type.csv.
Recovered VERBATIM from the session transcript of 13/12/2026 07:42 UTC (the code was run inline and not saved at the time); only the
input/output paths are parameterised. Linkage: annotation rows -> segmentation objects by (PatientID, finding_id), closest log-volume;
lesion type = median tl_texture (1 GGO, 2 part-solid, 3 solid) of ALL linked objects within 10 mm of the lesion centroid (no per-reader
de-duplication); category: <1.5 nonsolid, <2.5 part-solid, else solid (so a median of exactly 1.5 is part-solid).
usage: ~/paper_fm/venv/bin/python -I src/data_gate_texture.py <tables_dir> <out_csv> <out_json>"""
import sys, pandas as pd, numpy as np, json
tab, out_csv, out_json = sys.argv[1:4]
a=pd.read_csv(f"{tab}/LIDC-annot-NLST501-annotations.csv"); t=a[a.finding_type=="TL"].copy()
code={"GGO / Non-Solid":1,"Part Solid/Mixed":2,"Solid":3}; t["tx"]=t.tl_texture.map(code)
r=pd.read_csv("/home/smart/nlst/ann_raw.csv",dtype={"PatientID":str}); r=r[(r.source=="lidc_annot_nlst501")&r.obj.str.contains("finding_id",na=False)].copy()
r["fid"]=r.obj.str.extract(r"finding_id (\d+)").astype(int); r["pid"]=r.PatientID.astype(int); r=r.reset_index(drop=True); r["k"]=r.index
m=r.merge(t[["pid","finding_id","tx","extracted_volume","db"]],left_on=["pid","fid"],right_on=["pid","finding_id"],how="left")
m["dv"]=(np.log1p(m.extracted_volume.fillna(-1).clip(0))-np.log1p(m.vol_mm3)).abs().fillna(9)
m=m.sort_values("dv").drop_duplicates("k")
L=pd.read_csv("/home/smart/nlst/lesions.csv",dtype={"PatientID":str}); L=L[L.source=="lidc_annot_nlst501"].copy()
L["ref"]=(L.n_obj>=2)&(L.diam_mm>=3)
tx=[]
for _,l in L.iterrows():
    s=m[(m.PatientID==l.PatientID)]
    d=np.sqrt((s.x-l.x)**2+(s.y-l.y)**2+(s.z-l.z)**2); v=s.tx[(d<10)].dropna()
    tx.append(np.median(v) if len(v) else np.nan)
L["tx_med"]=tx
def cat(v): return "unknown" if np.isnan(v) else ("nonsolid" if v<1.5 else ("partsolid" if v<2.5 else "solid"))
L["type_reader"]=L.tx_med.map(cat); R=L[L.ref]
g=dict(nlst501_lesions=int(len(L)), reference=int(len(R)), ref_by_reader_type=R.type_reader.value_counts().to_dict(),
       ref_subsolid=int(R.type_reader.isin(["nonsolid","partsolid"]).sum()), median_texture_tie_note="median of 3-level reader texture; 1.5/2.5 cut")
print(json.dumps(g,indent=1)); json.dump(g,open(out_json,"w"),indent=1)
L[["aid","PatientID","tx_med","type_reader","ref"]].to_csv(out_csv,index=False)
