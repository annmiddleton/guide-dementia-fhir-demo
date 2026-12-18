"""Checks the generated data against the expected results in the Build decisions persona table."""
import json, glob
from datetime import date

fails = []
rows = json.load(open("synthetic/_results.json"))
for r in rows:
    if r["expected_tier"] != r["computed_tier"]:
        fails.append(f"{r['persona']}: tier expected {r['expected_tier']}, got {r['computed_tier']}")
    if r["expected_respite"] != r["computed_respite"]:
        fails.append(f"{r['persona']}: respite expected {r['expected_respite']}, got {r['computed_respite']}")

res = {}
for f in glob.glob("synthetic/resources/*.json"):
    x = json.load(open(f)); res[f"{x['resourceType']}/{x['id']}"] = x

# every reference resolves
def walk(o, path=""):
    if isinstance(o, dict):
        if "reference" in o and isinstance(o["reference"], str):
            yield o["reference"]
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
n_refs = 0
for k, x in res.items():
    for r in walk(x):
        n_refs += 1
        if r not in res: fails.append(f"{k}: unresolved reference {r}")

# ZBI item scores sum to the total Observation
for k, x in res.items():
    if x["resourceType"] == "Observation" and x["code"]["coding"][0]["code"] == "zbi22-total":
        qr = res[x["derivedFrom"][0]["reference"]]
        s = sum(i["answer"][0]["valueInteger"] for i in qr["item"])
        if s != x["valueInteger"]: fails.append(f"{k}: ZBI items sum {s} != total {x['valueInteger']}")
        if not 0 <= s <= 88: fails.append(f"{k}: ZBI out of range")

# caregiver scores sit on Patient with focus/performer = RelatedPerson (decision 1)
for k, x in res.items():
    if x["resourceType"] == "Observation" and x["code"]["coding"][0]["code"] == "zbi22-total":
        if not x["subject"]["reference"].startswith("Patient/") or not x["focus"][0]["reference"].startswith("RelatedPerson/"):
            fails.append(f"{k}: caregiver score placement wrong")

# PROMIS-10 pairing for QoL-PLWD: two surveys 12 months (+/- 60 days) apart
expect = {"p16a": "maintained", "p16b": "improved", "p16c": "excluded"}
for pid, want in expect.items():
    gph = sorted([x for x in res.values() if x["resourceType"] == "Observation" and x["subject"]["reference"] == f"Patient/{pid}"
                  and x["code"]["coding"][0]["code"] == "71971-6"], key=lambda x: x["effectiveDateTime"])
    gmh = sorted([x for x in res.values() if x["resourceType"] == "Observation" and x["subject"]["reference"] == f"Patient/{pid}"
                  and x["code"]["coding"][0]["code"] == "promis10-gmh-t"], key=lambda x: x["effectiveDateTime"])
    if len(gph) < 2:
        got = "excluded"
    else:
        gap = (date.fromisoformat(gph[1]["effectiveDateTime"]) - date.fromisoformat(gph[0]["effectiveDateTime"])).days
        if not 305 <= gap <= 425: got = "excluded"
        else:
            d1 = gph[1]["valueQuantity"]["value"] - gph[0]["valueQuantity"]["value"]
            d2 = gmh[1]["valueQuantity"]["value"] - gmh[0]["valueQuantity"]["value"]
            got = "improved" if d1 > 0 and d2 > 0 else ("maintained" if d1 >= 0 and d2 >= 0 else "declined")
    if got != want: fails.append(f"{pid}: PROMIS expected {want}, got {got}")

# 180-day rule: persona 11 reassessment must not create a tier Observation
if "Observation/p11-enc2-tier" in res: fails.append("p11: reassessment under 180 days produced a tier")

# multiple caregivers each have a ZBI (decision 2)
for pid in ["p05", "p17"]:
    zbis = {x["focus"][0]["reference"] for x in res.values() if x["resourceType"] == "Observation"
            and x["subject"]["reference"] == f"Patient/{pid}" and x["code"]["coding"][0]["code"] == "zbi22-total"}
    if len(zbis) < 2: fails.append(f"{pid}: expected ZBI for both caregivers")

# caregiver on Medicare links to own Patient record (decision 4)
if "Patient/p05-cg1-self" not in res: fails.append("p05: spouse Patient record missing")

# primary flag moved to daughter in p17
rp = res["RelatedPerson/p17-cg2"]
if not [e for e in rp["extension"] if e["url"].endswith("primary-caregiver")][0]["valueBoolean"]:
    fails.append("p17: daughter not flagged primary after reassessment")

# PMP v3.0: RCC tier, never respite (p09 from intake, p18 after a residence change)
for pid, enc in [("p09", "p09-enc1"), ("p18", "p18-enc2")]:
    t = res.get(f"Observation/{enc}-tier")
    if not t or t["valueCodeableConcept"]["coding"][0]["code"] != "tier-rcc": fails.append(f"{pid}: expected RCC tier at {enc}")
    elif t["component"][0]["valueBoolean"]: fails.append(f"{pid}: RCC tier must not be respite eligible")

# 30-day rule for residence changes: p18 reassessment 43 days after intake is accepted
if "Observation/p18-enc2-tier" not in res: fails.append("p18: residence reassessment after 43 days should be accepted (30-day rule)")

# memory care unit: p19 alignment ends with ineligible residence
ep = res["EpisodeOfCare/p19-alignment"]
if ep["status"] != "finished" or ep["extension"][0]["valueCodeableConcept"]["coding"][0]["code"] != "unalign-ineligible-residence":
    fails.append("p19: memory care move should end alignment for ineligible residence")

# no longer has dementia: p13 diagnosis refuted, MCI recorded, attestation present
if res["Condition/p13-dementia"]["verificationStatus"]["coding"][0]["code"] != "refuted": fails.append("p13: dementia Condition not refuted")
if "Condition/p13-mci" not in res or "Provenance/p13-no-dementia-attestation" not in res: fails.append("p13: MCI Condition or attestation missing")

# PAAF: one response per assessment, every linkId defined, sections follow Exhibit 6
q = res["Questionnaire/guide-paaf"]
def links(items):
    for i in items:
        yield i["linkId"]; yield from links(i.get("item", []))
qlinks = set(links(q["item"]))
encs = [k for k in res if k.startswith("Encounter/")]
paafs = [x for x in res.values() if x["resourceType"] == "QuestionnaireResponse" and x["questionnaire"].endswith("/guide-paaf")]
if len(paafs) != len(encs): fails.append(f"PAAF: {len(paafs)} responses for {len(encs)} assessments")
for x in paafs:
    bad = set(links(x["item"])) - qlinks
    if bad: fails.append(f"{x['id']}: unknown linkIds {bad}")
    secs = {i["linkId"] for i in x["item"]}
    if x["id"] == "p18-enc2-paaf" and secs != {"assessment", "patient", "clinician", "residence"}:
        fails.append(f"p18-enc2-paaf: residence reassessment sections {secs}")
    if x["id"] == "p10-enc2-paaf" and ("caregiver" not in secs or "promis" in secs):
        fails.append(f"p10-enc2-paaf: caregiver reassessment sections {secs}")

print("PMP v3.0 checks done")

print(f"{len(rows)} personas, {len(res)} resources, {n_refs} references checked")
print("ALL TESTS PASSED" if not fails else "FAILURES:\n" + "\n".join(fails))

# FAST rank property: 16 stages ranked 1..16 in order
cs = res["CodeSystem/guide-local"]
fast = [c for c in cs["concept"] if c["code"].startswith("fast-") and c["code"] != "fast-stage"]
ranks = [c["property"][0]["valueInteger"] for c in fast]
assert ranks == list(range(1, 17)) and fast[-1]["code"] == "fast-7f" and fast[7]["code"] == "fast-6c", "FAST rank wrong"
print("FAST rank check passed: 6c =", fast[7]["property"][0]["valueInteger"], ", 7f =", ranks[-1])
