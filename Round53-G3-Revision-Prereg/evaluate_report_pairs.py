"""Compare two previously published report sets; never invokes the scoring engine.
Inputs are the exact pinned PR report bytes in separate directories.
This script is only for the reserved retrospective subset (020..036).
"""
import argparse
import hashlib
import json
from pathlib import Path

import _kit as K
from histogram_compare import compare_histograms, reject_duplicate_keys, reject_nonfinite, finite_float

FIELDS=("shard_id","range","lane","relation","reducer","offset","sign",
        "engine_source_sha256","threshold","n_scored","candidates","n_candidates",
        "n_above_bar","above_bar","top_k","best","flagged_for_oracle")

def read(path, expected_blob):
    raw=path.read_bytes()
    actual=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if actual!=expected_blob:
        raise ValueError("Git blob pin mismatch")
    r=json.loads(raw,object_pairs_hook=reject_duplicate_keys,parse_constant=reject_nonfinite,parse_float=finite_float)
    if not isinstance(r,dict):
        raise ValueError("report must be an object")
    if K.canonical_sha(r)!=r.get("result_sha256"):
        raise ValueError("inconsistent canonical report hash")
    return r,actual

def pair(sid,a,b):
    equal_fields=[k for k in FIELDS if k not in a or k not in b or a[k]!=b[k]]
    n=a["n_scored"]
    if a["shard_id"]!=sid or b["shard_id"]!=sid or a["lane"]!="S2" or b["lane"]!="S2":
        raise ValueError("unexpected shard or lane")
    lo,hi=a["range"]
    if type(n) is not int or n!=hi-lo or not 50_000_000<=n<=60_000_000:
        raise ValueError("unexpected range size")
    if type(b["n_scored"]) is not int or b["n_scored"]!=n:
        raise ValueError("unequal totals")
    # Sparse reports must contain only positive values. Validate each via the same
    # histogram parser as verify_shard.py before constructing the replay array.
    from histogram_compare import histogram_counts
    for r in (a,b):
        if any(type(v) is not int or v<=0 for v in r["histogram_0p01"].values()):
            raise ValueError("nonpositive/noninteger sparse histogram count")
    replay=histogram_counts(b["histogram_0p01"],K.HIST_BINS,n)
    status,deltas,d=compare_histograms(a["histogram_0p01"],replay,K.HIST_BINS,n)
    return {"n_scored":n,"d":d,"changed_bins":len(deltas),
            "max_bin_abs_delta":max((abs(v) for _,v in deltas),default=0),
            "signed_deltas":deltas,"strict_mismatches":equal_fields,
            "classification":status,"pass":not equal_fields and status in ("exact","bounded")}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("x86_dir",type=Path)
    p.add_argument("arm_dir",type=Path)
    p.add_argument("blob_pins",type=Path,help="API-returned exact Git blob pins for both fixed commits")
    a=p.parse_args()
    pins=json.loads(a.blob_pins.read_text(encoding="utf8"))
    ids=[f"S2-{i:03d}" for i in range(20,37)]
    if set(pins)!=set(ids):
        p.error("pins must contain exactly S2-020..036")
    good=0
    for sid in ids:
        row={"shard":sid}
        try:
            x,xsha=read(a.x86_dir/(sid+".json"),pins[sid]["x86_blob"])
            y,ysha=read(a.arm_dir/(sid+".json"),pins[sid]["arm_blob"])
            row.update(x86_blob=xsha,arm_blob=ysha)
            row.update(pair(sid,x,y))
        except (ValueError,KeyError,TypeError,AttributeError,OSError) as e:
            row.update({"pass":False,"error":str(e)})
        good+=row["pass"]
        print(json.dumps(row,sort_keys=True))
    print(json.dumps({"passed":good,"total":len(ids),"phase":"retrospective report comparison, not engine validation"}))
    return 0 if good==len(ids) else 1

if __name__=="__main__":
    raise SystemExit(main())
