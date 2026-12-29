"""Unrun mocked CLI controls. No scoring engine, sweep, or network is executed."""
import contextlib
import copy
import io
import json
import math
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import _kit as K
import verify_shard as V

def fixture():
    lane = {"relation":"fixture", "reducer":"fixture", "offset":0, "sign":1,
            "engine_source_sha256":{"fixture":"0"*64}, "cand_bar":5.0, "claim_bar":6.0}
    shard = {"id":"FAKE-001", "lane":"synthetic", "from":0, "to":10}
    db = {"lanes":{"synthetic":lane}, "shards":[shard]}
    result = {"kit_version":1, "shard_id":"FAKE-001", "lane":"synthetic", "range":[0,10],
              "relation":"fixture", "reducer":"fixture", "offset":0, "sign":1,
              "engine_source_sha256":lane["engine_source_sha256"], "threshold":{"cand_bar":5.0,"claim_bar":6.0},
              "n_scored":10,"n_candidates":1,"n_above_bar":0,"best":[1,5.25],"above_bar":[],
              "top_k":[[1,5.25]],"histogram_0p01":{"400":8,"401":1,"525":1},
              "candidates":[[1,5.25]],"flagged_for_oracle":False}
    result["result_sha256"] = K.canonical_sha(result)
    return db, result

class Controls(unittest.TestCase):
    def run_case(self, result_change=None, replay_change=None, candidate_change=None, opt=False, gate=True,
                 raw_change=None, flags=None, rehash=True, rescore_change=None,
                 uniform_probe=False, window_case=False):
        db, res = fixture()
        if result_change:
            result_change(res)
            if rehash:
                res["result_sha256"] = K.canonical_sha(res)
        hist = [0]*K.HIST_BINS
        hist[400],hist[401],hist[525] = 8,1,1
        if replay_change:
            replay_change(hist)
        candidates = {1:5.25}
        if candidate_change:
            candidate_change(candidates)
        scores = {1:5.25, 2:4.5 if uniform_probe else 4.0}
        if rescore_change:
            rescore_change(scores)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"FAKE-001.json"
            raw = json.dumps(res)
            if raw_change:
                raw = raw_change(raw)
            path.write_text(raw, encoding="utf-8")
            argv = ["verify_shard.py", str(path), "--full","--k","0","--kc","0","--windows","0","--threads","1"]
            if opt:
                argv.append("--allow-adjacent-histogram-drift")
            if uniform_probe:
                argv += ["--k","1","--rng-seed","7"]
            if window_case:
                argv += ["--windows","1","--window-size","4","--rng-seed","7"]
            if flags is not None:
                argv = ["verify_shard.py",str(path)]+flags
            out = io.StringIO()
            rng = SimpleNamespace(sample=lambda pool,n: [], randrange=lambda *args: 2)
            sweeps = [(candidates,hist), ({2:5.25},hist)] if window_case else [(candidates,hist)]
            with patch.object(V.sys,"argv",argv), patch.object(K,"load_shards",return_value=db), \
                 patch.object(K,"build_engine",return_value=Path(d)) as build, \
                 patch.object(K,"run_gates",return_value=(gate,{})), \
                 patch.object(K,"sweep_window",side_effect=sweeps) as sweep, \
                 patch.object(V.random,"Random",return_value=rng), \
                 patch.object(K,"score_seeds",return_value=scores), \
                 contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    rc = V.main()
                except SystemExit as e:
                    rc = e.code
            return rc, out.getvalue(), build.call_count, sweep.call_count

    def test_exact(self):
        for opt in (False,True):
            rc,out,_,sweep=self.run_case(opt=opt)
            self.assertEqual((rc,sweep),(0,1))
            self.assertNotIn("BOUNDED",out)

    def test_adjacent_only_explicit(self):
        for delta in (-1,1):
            def move(h):
                h[400]+=delta
                h[401]-=delta
            self.assertEqual(self.run_case(replay_change=move)[0],1)
            rc,out,_,_=self.run_case(replay_change=move,opt=True)
            self.assertEqual(rc,0)
            self.assertIn("PASS (BOUNDED CONSISTENCY; NOT EXACT PROOF)",out)

    def test_nonadjacent_or_large_or_multiple(self):
        for d in ({400:-1,402:1},{400:-2,401:2},{400:-1,401:1,525:-1,526:1}):
            def move(h):
                for b,n in d.items(): h[b]+=n
            self.assertEqual(self.run_case(replay_change=move,opt=True)[0],1)

    def test_explicit_report_zero_remains_strict(self):
        def change(r): r["histogram_0p01"]["0"]=0
        self.assertEqual(self.run_case(result_change=change)[0],1)
        self.assertEqual(self.run_case(result_change=change,opt=True)[0],1)
        def move(h): h[400]-=1; h[401]+=1
        self.assertEqual(self.run_case(result_change=change,replay_change=move,opt=True)[0],1)

    def test_static_gates(self):
        cases = [
            ("range",[0,11]), ("n_scored",11), ("threshold",{"cand_bar":4.0,"claim_bar":6.0}),
            ("engine_source_sha256",{}), ("n_candidates",2),
            ("histogram_0p01",{"400":7,"401":1,"525":1}),
            ("histogram_0p01",{"0400":8,"401":1,"525":1}),
            ("histogram_0p01",{"400":True,"401":8,"525":1}),
            ("histogram_0p01",{"400":8.0,"401":1,"525":1}),
            ("histogram_0p01",{"400":9,"401":-1,"525":2}),
            ("histogram_0p01",{"400":8,"2600":1,"525":1}),
            ("candidates",[[1,5.25],[1,5.25]])]
        for key,value in cases:
            with self.subTest(key=key,value=value):
                rc,_,build,sweep=self.run_case(result_change=lambda r:r.update({key:value}),opt=True)
                self.assertEqual((rc,build,sweep),(1,0,0))
        rc,out,build,sweep=self.run_case(result_change=lambda r:r.update({"result_sha256":"0"*64}),rehash=False,opt=True)
        self.assertEqual((rc,build,sweep),(1,0,0))
        self.assertIn("result_sha256 does not recompute",out)
        rc,out,build,sweep=self.run_case(result_change=lambda r:r.update({"candidates":[[1,5.25],[1,5.25]],"n_candidates":2}),opt=True)
        self.assertEqual((rc,build,sweep),(1,0,0))
        self.assertIn("candidates not sorted/unique",out)

    def test_raw_duplicate_and_nonfinite(self):
        for mutate in (lambda s:s.replace('"400": 8','"400": 8, "400": 8'),
                       lambda s:s.replace('"400": 8','"400": 8, "\\u0034\\u0030\\u0030": 8'),
                       lambda s:s.replace('"n_scored": 10','"n_scored": 10, "n_scored": 10'),
                       lambda s:s.replace('5.25','NaN',1),
                       lambda s:s.replace('5.25','1e999',1),lambda s:"[]"):
            with self.subTest(mutate=mutate):
                self.assertEqual(self.run_case(raw_change=mutate,opt=True)[::2],(1,0))

    def test_candidate_and_score_fail_even_when_histogram_bounded(self):
        def move(h): h[400]-=1; h[401]+=1
        for change in (lambda c:c.clear(),lambda c:c.update({2:5.25}),
                       lambda c:c.update({1:math.nextafter(5.25,math.inf)})):
            self.assertEqual(self.run_case(candidate_change=change,replay_change=move,opt=True)[0],1)
        self.assertEqual(self.run_case(rescore_change=lambda s:s.update({1:math.nextafter(5.25,math.inf)}),
                                       replay_change=move,opt=True)[0],1)

    def test_bounded_does_not_override_other_replay_gates(self):
        def move(h): h[400]-=1; h[401]+=1
        rc,out,_,sweep=self.run_case(replay_change=move,opt=True,uniform_probe=True)
        self.assertEqual((rc,sweep),(1,1))
        self.assertIn("reports empty",out)
        rc,out,_,sweep=self.run_case(replay_change=move,opt=True,window_case=True)
        self.assertEqual((rc,sweep),(1,2))
        self.assertIn("candidate set differs",out)

    def test_gate_failure(self):
        rc,_,build,sweep=self.run_case(gate=False,opt=True)
        self.assertEqual((rc,build,sweep),(2,1,0))

    def test_flag_requires_full(self):
        for flags in (["--allow-adjacent-histogram-drift"],["--full","--no-rescore","--allow-adjacent-histogram-drift"]):
            self.assertEqual(self.run_case(flags=flags)[::2],(2,0))

if __name__=="__main__":
    unittest.main()
