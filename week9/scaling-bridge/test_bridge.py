import json
import unittest
from pathlib import Path

from bridge_policy import CORE, choose
from bridge import SLOTS, schedule
from audit import check_requests
from summarize import contrasts


class BridgeTest(unittest.TestCase):
    def test_mode_and_live_are_independent(self):
        for mode in (1, 2):
            for pressure in (False, True):
                q = {"coin": mode}
                cap = 2048 if mode == 1 else 8192
                reduced = 4096 if mode == 2 and pressure else cap
                self.assertEqual(choose("coin", q, pressure), (mode, cap, False))
                self.assertEqual(choose("coin-arrival", q, pressure), (mode, reduced, False))
                self.assertEqual(choose("coin-live", q, pressure), (mode, reduced, True))
        self.assertEqual(choose("arrival", {}, True), (2, 4096, False))
        self.assertEqual(choose("arrival", {}, False), (2, 8192, False))
        self.assertEqual(choose("fixed4k", {}, True), (2, 4096, False))
        self.assertEqual(choose("fixed8k", {}, True), (2, 8192, False))

    def test_filler_needs_no_coin_assignment(self):
        for arm in (*CORE, "combined", "shuffle-load"):
            for pressure in (False, True):
                self.assertEqual(choose(arm, {}, pressure, request_class="filler"),
                                 (2, 1024, False))

    def test_workload_and_schedule(self):
        manifest = json.loads(Path("bridge-workload.json").read_text())
        self.assertEqual(len(CORE), 6)
        ids = []
        for b in manifest["blocks"]:
            questions = b["questions"]
            ids.extend(q["question_id"] for q in questions)
            for source in ("gsm8k", "math", "omni"):
                self.assertEqual(sum(q["source"] == source for q in questions), 12)
            plan = schedule(questions, manifest["calibration"], 30)
            self.assertEqual(len(plan), 56 if SLOTS == 16 else 64)
            self.assertEqual(sum(label == "signal" for _,label,_ in plan), 36)
            self.assertEqual([t for _,_,t in plan], sorted(t for _,_,t in plan))
        self.assertEqual(len(set(ids)), 72)

    def test_admission_audit_detects_cut(self):
        trace = {"class": "signal", "coin": 2}
        request = dict(complete=True,error=None,preemptions=0,answer_cap=2048,mode=2,
                       initial_budget=4096,cue_start=2,cue_ids=[9],token_ids=[1,2,9,3],
                       contract="legacy",waiting_at_arrival=8,cut_events=[],final_budget=4096,
                       key="test")
        summary = {"cuts":0,"binding_cuts":0}
        self.assertEqual(check_requests([request],[trace],"coin-arrival",8,summary)["reductions"], 1)
        request["cut_events"] = [dict(budget=4096)]
        with self.assertRaisesRegex(RuntimeError,"Unexpected cut"):
            check_requests([request],[trace],"coin-arrival",8,summary)

    def test_matched_contrasts(self):
        a = dict(block="block-1", trace_sha256="trace", planned=36,
                 arm="coin-arrival",correct_on_time=22,correct=26)
        b = dict(a,arm="arrival",correct_on_time=20)
        self.assertTrue(contrasts([a,b])[0]["meets_screen"])
        with self.assertRaisesRegex(ValueError,"Unmatched"):
            contrasts([a,dict(b,trace_sha256="other")])


if __name__ == "__main__":
    unittest.main()
