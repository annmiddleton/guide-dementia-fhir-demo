"""Consistency checks between FSH definitions and example data (stand-in until SUSHI and the IG Publisher run)."""
import json, glob, re
fsh = "".join(open(f).read() for f in glob.glob("input/fsh/*.fsh"))
ids = set(re.findall(r"^Id:\s*(\S+)", fsh, re.M))
codes = set(re.findall(r"^\* #(\S+)", fsh, re.M))
C = "https://annmiddleton.github.io/guide-dementia-fhir-demo"
fails = []; n = 0
def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
for f in glob.glob("input/examples/*.json") + glob.glob("input/resources/*.json"):
    r = json.load(open(f)); n += 1
    for p in r.get("meta", {}).get("profile", []):
        if p.startswith(C) and p.rsplit("/", 1)[1] not in ids: fails.append(f"{f}: profile {p} not defined")
    for o in walk(r):
        if o.get("system") == f"{C}/CodeSystem/guide-local" and o.get("code") not in codes: fails.append(f"{f}: unknown code {o.get('code')}")
        if o.get("system") == f"{C}/CodeSystem/cg-answers" and o.get("code") not in codes: fails.append(f"{f}: unknown answer {o.get('code')}")
        if "url" in o and isinstance(o["url"], str) and o["url"].startswith(f"{C}/StructureDefinition/") and o["url"].rsplit("/",1)[1] not in ids:
            fails.append(f"{f}: extension {o['url']} not defined")
    # profile-specific checks mirroring the FSH constraints
    prof = (r.get("meta", {}).get("profile") or [""])[0].rsplit("/", 1)[-1]
    if prof == "guide-caregiver-burden":
        if not (r.get("focus") and r.get("performer") and len(r.get("derivedFrom", [])) == 1 and 0 <= r["valueInteger"] <= 88): fails.append(f"{f}: burden constraints")
    if prof == "guide-zbi-response":
        if len(r["item"]) != 22 or any("text" in i for i in r["item"]) or not r.get("author"): fails.append(f"{f}: ZBI response constraints")
    if prof == "guide-tier":
        if len(r.get("derivedFrom", [])) < 3 or len(r.get("component", [])) != 1: fails.append(f"{f}: tier constraints")
    if prof == "guide-dementia-staging":
        c = r["code"]["coding"][0]["code"]
        if c == "cdr-global" and r["valueQuantity"]["value"] not in (0, 0.5, 1, 2, 3): fails.append(f"{f}: CDR value")
        if not r.get("performer"): fails.append(f"{f}: staging performer")
    if prof == "guide-alignment" and r["status"] == "finished":
        if not (r["period"].get("end") and r.get("extension")): fails.append(f"{f}: unalignment constraints")
    if prof == "guide-caregiver":
        if not any(e["url"].endswith("primary-caregiver") for e in r.get("extension", [])): fails.append(f"{f}: primary flag")
    if prof == "guide-assessment-encounter":
        if not r.get("episodeOfCare") or not any(c["code"].startswith("assess-") for t in r["type"] for c in t["coding"]): fails.append(f"{f}: encounter constraints")
print(f"{n} files checked against {len(ids)} FSH ids and {len(codes)} codes")
print("CONSISTENCY OK" if not fails else "\n".join(fails[:40]))
