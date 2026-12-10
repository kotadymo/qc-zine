"""Validate frozen fictional teaching CSVs. Python 3.10+, standard library."""
import csv
import math
import statistics as st
from pathlib import Path
from collections import Counter

DATA = Path(__file__).resolve().parents[1] / "data"
EXPECTED = {"base":6,"items":1200,"final_summary":8,"spc_weights":375,"spc_counts":50,"spc_individual":35,"test_weights":137,"test_paired":20,"test_counts":2,"test_contingency":2,"inspection":50,"measurement":60,"sensory":36,"regression":30,"doe":30,"confirmation":24,"reliability":64}
def read(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
def check(ok, label):
    if not ok:
        raise ValueError(label)
def unique(rows, keys):
    return len({tuple(r[k] for k in keys) for r in rows}) == len(rows)
def validate():
    ds = {name:read(name) for name in EXPECTED}
    for name, n in EXPECTED.items():
        check(len(ds[name]) == n, name + " row count")
        check(all(all(v is not None and v != "" for v in r.values()) for r in ds[name]), name + " missing")
    x = ds["items"]
    flags = ["underweight","overweight","crack","deformation","packaging"]
    check(unique(x, ["item_id"]), "unique items")
    check(Counter((r["phase"],r["line"],r["day"]) for r in x) == Counter({(p,l,str(d)):10 for p in ("baseline","final") for l in "ABC" for d in range(1,21)}), "sampling design")
    for r in x:
        w = float(r["weight_g"])
        v = [int(r[k]) for k in flags]
        check(all(k in (0,1) for k in v), "binary flags")
        check(v[:2] == [int(w<98),int(w>102)], "weight flags")
        check(sum(v)==int(r["defect_count"]) and int(sum(v)>0)==int(r["nonconforming"]), "defect reconciliation")
    for s in ds["final_summary"]:
        rr = [r for r in x if r["phase"]==s["phase"] and (s["line"]=="ALL" or r["line"]==s["line"])]
        w = [float(r["weight_g"]) for r in rr]
        check(len(rr)==int(s["n"]), "summary n")
        for key in ("nonconforming","defect_count"):
            check(sum(int(r[key]) for r in rr)==int(s[key]), "summary "+key)
        check(math.isclose(st.mean(w),float(s["mean_g"]),abs_tol=5.1e-7), "summary mean")
        check(math.isclose(st.stdev(w),float(s["sample_sd_g"]),abs_tol=5.1e-7), "summary sample sd")
    for name in ("spc_counts","test_counts"):
        for r in ds[name]:
            n,k,c = (int(r[key]) for key in ("inspected","nonconforming","defect_count"))
            check(0<=k<=n and c>=k, name+" count integrity")
    check(Counter((r["phase"],r["group"]) for r in ds["spc_weights"]) == Counter({(p,str(g)):5 for p in ("reference","monitor","post_trial") for g in range(1,26)}), "SPC group design")
    check(unique(ds["spc_weights"],["phase","group","order"]), "SPC group order")
    check(unique(ds["test_paired"],["pair_id"]), "paired IDs")
    check(unique(ds["test_weights"],["group","sample_id"]), "independent sample IDs")
    check(all(int(r["weight_nonconforming"])==int(not 98<=float(r["weight_g"])<=102) for r in ds["inspection"]), "inspection flags")
    check(Counter((r["material"],r["condition"]) for r in ds["doe"]) == Counter({(m,c):5 for m in ("M1","M2") for c in ("L","M","H")}), "DOE balanced cells")
    check(unique(ds["doe"],["material","condition","replicate"]) and sorted(int(r["run_order"]) for r in ds["doe"])==list(range(1,31)), "DOE order")
    check(all(1<=int(r[k])<=5 for r in ds["sensory"] for k in ("taste","aroma","texture","appearance")), "sensory scale")
    check(all(float(r["operating_h"])>0 and float(r["repair_h"])>0 and r["failure"]=="1" for r in ds["reliability"]), "reliability durations")
    print("PASS:", len(ds), "CSV files,", sum(EXPECTED.values()), "rows; integrity checks")
    for s in ds["final_summary"]:
        if s["line"]=="ALL":
            print(s["phase"], "n=",s["n"],"nonconforming=",s["nonconforming"],"rate=",round(int(s["nonconforming"])/int(s["n"])*100,2))
if __name__ == "__main__":
    validate()
