"""Pure synthetic structural examples, not a model or quality evaluator."""
from copy import deepcopy
from hashlib import sha256
import json
import unittest

def digest(x):
    return sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def validate(r):
    errors = []
    if len({digest(t["method"]) for t in r["traces"]}) != 1:
        errors.append("method-version")
    if not r["heldout"]["unseen"] or r["heldout"]["mechanism"] in r["fit_mechanisms"]:
        errors.append("heldout")
    for t in r["traces"]:
        for step in t["steps"]:
            if any(f["available_at"] > step["at"] for f in step["inputs"]):
                errors.append("future-input")
    if digest(r["traces"][0]["steps"][:2]) != digest(r["traces"][1]["steps"][:2]):
        errors.append("common-prefix")
    for t in r["traces"]:
        event = t["outcome"]
        if not all(event.get(k) for k in ("action", "response", "state")):
            errors.append("causal-record")
    if r["expect_state_difference"] and r["traces"][0]["outcome"]["state"] == r["traces"][1]["outcome"]["state"]:
        errors.append("effect")
    return set(errors)

def example():
    method = {"version": 1, "goal": "derive a result from observed actions"}
    common = [
        {"at": 0, "inputs": [{"key": "initial", "available_at": 0}]},
        {"at": 1, "inputs": [{"key": "shared-observation", "available_at": 1}]}
    ]
    return {"fit_mechanisms": ["route-selection"], "heldout": {"unseen": True, "mechanism": "resource-allocation"},
            "expect_state_difference": True, "traces": [
        {"method": deepcopy(method), "steps": deepcopy(common) + [{"at": 2, "inputs": [{"key":"choice-a","available_at":2}]}],
         "outcome": {"action": "reorder", "response":"resource reserved", "state":"queued"}},
        {"method": deepcopy(method), "steps": deepcopy(common) + [{"at": 2, "inputs": [{"key":"choice-b","available_at":2}]}],
         "outcome": {"action": "release", "response":"resource free", "state":"available"}}]}

class StructuralExamples(unittest.TestCase):
    def check_fault(self, edit, code):
        r=example(); edit(r); self.assertIn(code, validate(r))
    def test_positive(self): self.assertEqual(validate(example()), set())
    def test_method_changes(self): self.check_fault(lambda r:r["traces"][1]["method"].update(version=2),"method-version")
    def test_fake_heldout(self): self.check_fault(lambda r:r["heldout"].update(mechanism="route-selection"),"heldout")
    def test_future_input(self): self.check_fault(lambda r:r["traces"][0]["steps"][2]["inputs"][0].update(available_at=3),"future-input")
    def test_common_prefix(self): self.check_fault(lambda r:r["traces"][1]["steps"][0]["inputs"][0].update(key="different"),"common-prefix")
    def test_missing_action(self): self.check_fault(lambda r:r["traces"][0]["outcome"].pop("action"),"causal-record")
    def test_effect_missing(self): self.check_fault(lambda r:r["traces"][1]["outcome"].update(state="queued"),"effect")

if __name__ == "__main__":
    unittest.main(verbosity=2)
