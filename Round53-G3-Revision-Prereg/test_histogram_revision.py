"""Development-only mocked verification; no actual engine calls."""
import contextlib
import io
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import _kit as K
import verify_shard as V
from histogram_compare import compare_histograms, HISTOGRAM_MOVE_CAP

N = 57_000_000
def fixture():
    lane = {"relation":"fixture","reducer":"fixture","offset":0,"sign":1,
            "engine_source_sha256":{"fixture":"0"*64},"cand_bar":5.0,"claim_bar":6.0}
    s = {"id":"FAKE-001","lane":"S2","from":0,"to":N}
    db = {"lanes":{"S2":lane},"shards":[s]}
    r = {"kit_version":1,"shard_id":"FAKE-001","lane":"S2","range":[0,N],
         "relation":"fixture","reducer":"fixture","offset":0,"sign":1,
         "engine_source_sha256":lane["engine_source_sha256"],"threshold":{"cand_bar":5.0,"claim_bar":6.0},
         "n_scored":N,"n_candidates":1,"n_above_bar":0,"best":[1,5.25],"above_bar":[],
         "top_k":[[1,5.25]],"histogram_0p01":{"400":N-101,"401":100,"525":1},
         "candidates":[[1,5.25]],"flagged_for_oracle":False}
    r["result_sha256"]=K.canonical_sha(r)
    return db,r

class Controls(unittest.TestCase):
    def check(self, moved=0, opt=True, change=None, raw=None, gate=True, candidates=None,
              score_error=False, window_error=False, empty_probe=False, extra_flags=(),
              rehash=True):
        db,r=fixture()
        if change:
            change(db,r)
            if rehash: r["result_sha256"]=K.canonical_sha(r)
        h=[0]*K.HIST_BINS
        h[400],h[401],h[525]=N-101,100,1
        h[400]-=moved
        h[777]+=moved
        c={1:5.25} if candidates is None else candidates
        def sweeper(bdir,lane,a,b,threads):
            if (a,b)==(0,N): return c,h
            got={s:p for s,p in c.items() if a<=s<b}
            if window_error: got[a]=6.5
            return got,h
        def scorer(bdir,lane,seeds):
            return {s:(math.nextafter(5.25,math.inf) if score_error else 5.25) if s==1
                    else (4.5 if empty_probe else 4.0) for s in seeds}
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"FAKE-001.json"
            data=json.dumps(r)
            path.write_text(raw(data) if raw else data,encoding="utf-8")
            argv=["verify_shard.py",str(path),"--full","--threads","1","--rng-seed","7"]
            if opt: argv+=["--allow-bounded-histogram-drift"]
            argv+=list(extra_flags)
            buf=io.StringIO()
            with patch.object(V.sys,"argv",argv),patch.object(K,"load_shards",return_value=db), \
                 patch.object(K,"build_engine",return_value=Path(td)) as build, \
                 patch.object(K,"run_gates",return_value=(gate,{})), \
                 patch.object(K,"sweep_window",side_effect=sweeper) as sweep, \
                 patch.object(K,"score_seeds",side_effect=scorer), \
                 contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
                try: rc=V.main()
                except SystemExit as e: rc=e.code
            return rc,buf.getvalue(),build.call_count,sweep.call_count

    def test_exact(self):
        for opt in (False,True):
            rc,out,_,sweep=self.check(opt=opt)
            self.assertEqual((rc,sweep),(0,9))
            self.assertNotIn("PASS (BOUNDED",out)
    def test_threshold_and_nonadjacent(self):
        self.assertEqual(HISTOGRAM_MOVE_CAP,16)
        for n in (1,15,16):
            self.assertEqual(self.check(moved=n,opt=False)[0],1)
            rc,out,_,_=self.check(moved=n)
            self.assertEqual(rc,0)
            self.assertIn("PASS (BOUNDED CONSISTENCY; NOT EXACT PROOF)",out)
        self.assertEqual(self.check(moved=17)[0],1)
    def test_one_bin_delta_three_and_multiple_transfers(self):
        self.assertEqual(compare_histograms({"0":20,"1":20},[17,17,3,3],4,40)[0],"bounded")
        self.assertEqual(compare_histograms({"0":20,"1":20},[11,12,9,8],4,40)[0],"different")
    def test_unequal_totals_and_invalid_types(self):
        for bad in ([19,20,0,0],[20,True,19,0],[20,-1,21,0],[20,20,0]):
            with self.assertRaises(ValueError): compare_histograms({"0":20,"1":20},bad,4,40)
    def test_explicit_zero(self):
        def change(db,r):r["histogram_0p01"]["0"]=0
        for opt in (False,True):
            self.assertEqual(self.check(opt=opt,change=change)[0],1)
        self.assertEqual(self.check(moved=3,change=change)[0],1)
    def test_static_checks(self):
        changes=[("range",[0,N+1]),("n_scored",N-1),("threshold",{}),
                 ("engine_source_sha256",{}),("n_candidates",2),
                 ("histogram_0p01",{"400":N-1,"401":0}),
                 ("histogram_0p01",{"0400":N}),
                 ("histogram_0p01",{"400":True,"401":N-1}),
                 ("candidates",[[1,5.25],[1,5.25]])]
        for key,value in changes:
            with self.subTest(key=key):
                rc,_,build,sweep=self.check(moved=1,change=lambda db,r:r.update({key:value}))
                self.assertEqual((rc,build,sweep),(1,0,0))
        self.assertEqual(self.check(change=lambda db,r:r.update({"result_sha256":"0"*64}),rehash=False)[0],1)
    def test_raw_duplicate_nonfinite(self):
        for mutate in (lambda s:s.replace('"n_scored": 57000000','"n_scored": 57000000, "n_scored": 57000000'),
                       lambda s:s.replace('5.25','NaN',1),lambda s:s.replace('5.25','1e999',1),lambda s:"[]"):
            self.assertEqual(self.check(raw=mutate)[0],1)
    def test_candidate_strict(self):
        for c in ({},{2:5.25},{1:math.nextafter(5.25,math.inf)}):
            self.assertEqual(self.check(moved=2,candidates=c)[0],1)
    def test_score_strict(self):
        self.assertEqual(self.check(moved=2,score_error=True)[0],1)
    def test_window_strict(self):
        self.assertEqual(self.check(moved=2,window_error=True)[0],1)
    def test_empty_bin_strict(self):
        self.assertEqual(self.check(moved=2,empty_probe=True)[0],1)
    def test_engine_gate_strict(self):
        rc,_,build,sweep=self.check(moved=2,gate=False)
        self.assertEqual((rc,build,sweep),(2,1,0))
    def test_sampling_not_reduced(self):
        for flag,value in (("--k","0"),("--kc","0"),("--windows","0"),("--window-size","1")):
            rc,_,build,sweep=self.check(extra_flags=(flag,value))
            self.assertEqual((rc,build,sweep),(2,0,0))
    def test_no_rescore_forbidden(self):
        self.assertEqual(self.check(extra_flags=("--no-rescore",))[0],2)
    def test_other_lane_ineligible(self):
        def change(db,r):
            db["lanes"]["OTHER"]=db["lanes"].pop("S2")
            db["shards"][0]["lane"]=r["lane"]="OTHER"
        self.assertEqual(self.check(moved=1,change=change)[0],1)
    def test_extra_top_k_fail(self):
        def change(db,r):r["top_k"].append([2,4.0])
        self.assertEqual(self.check(moved=1,change=change)[0],1)
if __name__=="__main__": unittest.main()
