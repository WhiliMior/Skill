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

# Standalone fabricated counterfactuals. No external service or language parser.
FIXED = {"revision": 2, "stock": "linen", "width_mm": 18, "owner": "local-demo"}
PATTERNS = {"stripes", "dots"}


def old_label(reply):
    # Deliberately brittle illustrative policy: force echo of all known fields.
    if type(reply) is not dict or set(reply) != set(FIXED) | {"pattern"}:
        return None
    return dict(reply) if all(reply[k] == v for k, v in FIXED.items()) and type(reply["pattern"]) is str and reply["pattern"] in PATTERNS else None


def projected_label(reply, owner, measured_width):
    # The measurement and caller identity are separate authoritative toy inputs.
    if owner != FIXED["owner"] or measured_width != FIXED["width_mm"]:
        return None
    if type(reply) is not dict or type(reply.get("pattern")) is not str or reply["pattern"] not in PATTERNS:
        return None
    return {**FIXED, "pattern": reply["pattern"]}


# A fabricated capability matrix for one selected service/protocol/model tuple.
CAPABILITIES = {
    ("service-a", "endpoint-one", "variant-x"): {"strict_schema": True, "json_object": True},
    ("service-a", "endpoint-two", "variant-x"): {"strict_schema": False, "json_object": True},
    ("service-b", "endpoint-one", "variant-y"): {"strict_schema": False, "json_object": False},
}


def old_request(selected):
    # Deliberately fictional flawed rule: assume all endpoints support schema.
    return {"destination": selected, "format": "strict_schema"}


def planned_request(selected, allow_json_object):
    supported = CAPABILITIES.get(selected, {})
    if supported.get("strict_schema") is True:
        return {"destination": selected, "format": "strict_schema"}
    if allow_json_object and supported.get("json_object") is True:
        return {"destination": selected, "format": "json_object"}
    return None


def simulated_transport(request):
    # A fixture, not network transport or a capability discovery routine.
    if request is None:
        return "not-dispatched"
    allowed = CAPABILITIES.get(request["destination"], {})
    return "accepted-format" if allowed.get(request["format"]) is True else "unsupported-or-unknown"


def safe_stage(mark, matched, _untrusted_detail):
    known = {"transport", "parse", "schema", "finish", "accepted"}
    return {"stage": mark if type(mark) is str and mark in known else "unknown",
            "binding_matches": matched is True}


def old_prose_check(text):
    # Wrong on purpose: a toy word gate rejects dialogue and quoted names.
    return '"' not in text and "I" not in text


def trusted_record(text, event):
    # The narrative is archived as expression. This example never interprets it.
    # event stands for independent authoritative input, NOT model metadata.
    fact = None
    if (type(event) is dict and event.get("proven") is True and
            (event.get("owner"), event.get("stage"), event.get("action")) == ("local-demo", "current", "filed") and
            type(event.get("object")) is str and event["object"]):
        fact = {"owner": "local-demo", "action": "filed", "object": event["object"]}
    return {"expression": text, "fact": fact}


class ContractExamples(unittest.TestCase):
    def test_required_projection_and_separate_authority(self):
        expected = {**FIXED, "pattern": "dots"}
        self.assertEqual(old_label(expected), expected)
        for reply in ({"pattern": "dots"},
                      {"pattern": "dots", "explanation": "a short decorative note"},
                      {"pattern": "dots", "revision": 999, "owner": "untrusted",
                       "width_mm": 999, "data": {"category": "other"}}):
            with self.subTest(reply=reply):
                self.assertIsNone(old_label(reply))
                actual = projected_label(reply, "local-demo", 18)
                self.assertEqual(actual, expected)
                self.assertEqual(digest(actual), digest(expected))
        for bad in ({}, {"pattern": "not-in-catalog"}, {"pattern": ["dots"]}, []):
            self.assertIsNone(projected_label(bad, "local-demo", 18))
            self.assertIsNone(old_label(bad))
        self.assertIsNone(projected_label({"pattern": "dots"}, "wrong-owner", 18))
        self.assertIsNone(projected_label({"pattern": "dots"}, "local-demo", 19))

    def test_selected_capability_and_safe_unknown_phase(self):
        strict = ("service-a", "endpoint-one", "variant-x")
        basic = ("service-a", "endpoint-two", "variant-x")
        absent = ("service-b", "endpoint-one", "variant-y")
        unknown = ("service-a", "endpoint-one", "unlisted")
        self.assertEqual(simulated_transport(old_request(basic)), "unsupported-or-unknown")
        for selected, fmt in ((strict, "strict_schema"), (basic, "json_object")):
            request = planned_request(selected, True)
            self.assertEqual(request, {"destination": selected, "format": fmt})
            self.assertEqual(simulated_transport(request), "accepted-format")
        for selected in (absent, unknown):
            self.assertEqual(simulated_transport(planned_request(selected, True)), "not-dispatched")
        self.assertIsNone(planned_request(basic, False))
        for stage in ("transport", "parse", "schema", "finish", "accepted", "unlisted"):
            marker = safe_stage(stage, False, {"raw": "do not copy me"})
            self.assertEqual(marker, {"stage": stage if stage != "unlisted" else "unknown",
                                      "binding_matches": False})
            self.assertNotIn("raw", marker)

    def test_expression_is_not_memory_or_permission(self):
        text = 'I heard someone say "The form is filed."'
        self.assertFalse(old_prose_check(text))
        self.assertEqual(trusted_record(text, None), {"expression": text, "fact": None})
        authority = {"owner": "local-demo", "stage": "current", "action": "filed",
                     "proven": True, "object": "document-1"}
        expected = {"owner": "local-demo", "action": "filed", "object": "document-1"}
        self.assertEqual(trusted_record(text, authority)["fact"], expected)
        for wrong in ({"owner": "another"}, {"stage": "prior"}, {"proven": False}, {"proven": 1},
                      {"action": "planned"}, {"object": ""}):
            self.assertIsNone(trusted_record(text, {**authority, **wrong})["fact"])
        self.assertIsNone(trusted_record("It is certainly filed.", None)["fact"])


# Standalone toy exhibit: expression admission does not authorize an order.
EXHIBIT = "A lamp casts a long shadow."
def old_exhibit_brief(reply):
    return isinstance(reply, dict) and reply.get("brief") == EXHIBIT

def exhibit_decision(reply, scope, grant, remaining, order):
    if type(reply) is not dict or "brief" not in reply:
        return "invalid"
    brief = reply["brief"]
    if brief is None:
        return "no-order"
    if type(brief) is not str or not brief.strip() or len(brief) > 100:
        return "invalid"
    # These are independent fixture inputs, not values supplied by the author.
    if scope != ("display-1", "panel-2") or grant is not True or remaining < 1 or order != "not-sent":
        return "hold"
    return "eligible"

class OptionalBriefExamples(unittest.TestCase):
    def test_word_matching_is_not_structural_admission(self):
        for text in ('A card labelled "Light" beside the lamp.',
                     'A glowing fixture with an elongated shadow.',
                     'Show how the shadow changes if the lamp moves.'):
            with self.subTest(text=text):
                reply = {"brief": text}
                self.assertFalse(old_exhibit_brief(reply))
                self.assertEqual(exhibit_decision(reply, ("display-1", "panel-2"), True, 1, "not-sent"), "eligible")

    def test_optional_output_and_independent_order_controls(self):
        def decide(reply, scope=("display-1", "panel-2"), grant=True, remaining=1, order="not-sent"):
            return exhibit_decision(reply, scope, grant, remaining, order)
        self.assertEqual(decide({"brief": None}), "no-order")
        for invalid in ({}, {"brief": ""}, {"brief": " "}, {"brief": []}, {"brief": "a"*101}):
            self.assertEqual(decide(invalid), "invalid")
        for change in ({"scope": ("display-2", "panel-2")}, {"scope": ("display-1", "panel-3")},
                       {"grant": False}, {"remaining": 0}, {"order": "sent"}, {"order": "unknown"}):
            self.assertEqual(decide({"brief": EXHIBIT}, **change), "hold")
        self.assertEqual(decide({"brief": EXHIBIT}), "eligible")

if __name__ == "__main__":
    unittest.main(verbosity=2)
