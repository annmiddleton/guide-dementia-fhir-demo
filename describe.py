"""Writes example names, descriptions, profile links, and persona groups into sushi-config.yaml."""
import json, glob, os
import generate as g

MARK = "# ---- BEGIN GENERATED RESOURCES"
P = {p["pid"]: p for p in g.P}
LOCAL_DISP = {c: d for c, d, _ in g.LOCAL_CODES}
q = json.dumps  # JSON strings are valid YAML scalars

def code_of(r): return r["code"]["coding"][0]["code"]

def owner(rid):
    for pid in sorted(P, key=len, reverse=True):
        if rid == pid or rid.startswith(pid + "-"): return pid
    return None

def assess_label(enc):
    return LOCAL_DISP[[c["code"] for t in enc["type"] for c in t["coding"]][0]].lower()

def enc_reason(enc):
    rc = enc.get("reasonCode")
    return LOCAL_DISP[rc[0]["coding"][0]["code"]].split(" (")[0].lower() if rc else ""

def encs_of(pid, res):
    return sorted((r for k, r in res.items() if k.startswith("Encounter/") and owner(r["id"]) == pid), key=lambda e: e["period"]["start"])

def tier_text(t):
    return t["valueCodeableConcept"]["coding"][0]["display"].lower().replace("rcc", "RCC")

def cg_history(pid, key):
    """Dates this caregiver was primary vs secondary, from the persona's assessments."""
    prim = [a["date"] for a in P[pid]["assessments"] if a.get("primary") == key]
    first = P[pid]["assessments"][0]["date"]
    return prim, first

def describe(r, res):
    rt, rid = r["resourceType"], r["id"]; pid = owner(rid)
    dsc = P[pid]['desc'] if pid else ""
    who = f"{pid} ({dsc if dsc[:2].isupper() else dsc[0].lower() + dsc[1:]})" if pid else ""
    enc = res.get(r.get("encounter", {}).get("reference", ""))
    when = f"{assess_label(enc)}, {enc['period']['start'][:10]}" if enc else ""
    if rt == "Patient":
        if rid.endswith("-self"): return f"Caregiver's own Medicare Patient record, linked to RelatedPerson {rid[:-5]}", "Caregiver Patient record"
        return f"Persona {pid}: {P[pid]['desc']}", f"Patient {pid}"
    if rt == "RelatedPerson":
        rel = r["relationship"][0]["coding"][0]["display"]
        if rid.endswith("-rep"):
            return f"{rel.capitalize()}, legal representative (not a caregiver), for {who}", f"{rid} legal representative"
        key = rid.split("-")[-1]; cg = P[pid]["caregivers"][key]
        prim, first = cg_history(pid, key)
        died = cg.get("deceased")
        if prim and prim[0] != first: role = f"primary caregiver from {prim[0]} (secondary before)"
        elif prim and died: role = f"primary caregiver until death on {died}"
        elif prim: role = "primary caregiver"
        elif died: role = f"secondary caregiver until death on {died}"
        else: role = "secondary caregiver"
        return f"{rel.capitalize()}, {role}, for {who}", f"{rid} {role.split(' ')[0]} caregiver"
    if rt == "Encounter":
        lab = assess_label(r); why = enc_reason(r)
        if pid == "p13" and lab == "unalignment": why += ", after further review found mild cognitive impairment rather than dementia"
        d = f"{lab.capitalize()}{' (' + why + ')' if why else ''} on {r['period']['start'][:10]} for {who}"
        if lab == "reassessment" and f"Observation/{rid}-tier" not in res:
            d += "; not accepted for re-tiering (under 180 days since the last accepted assessment), so the earlier tier stays"
        return d, f"{rid} {lab}"
    if rt == "EpisodeOfCare":
        s = f"ended {r['period'].get('end', '')[:10]} (" + LOCAL_DISP[r['extension'][0]['valueCodeableConcept']['coding'][0]['code']].split(' (')[0].lower() + ")" if r["status"] == "finished" else "active"
        return f"GUIDE alignment for {who}, {s}", f"{rid}"
    if rt == "Observation":
        c = code_of(r)
        if c == "cdr-global": v = f"CDR global score {r['valueQuantity']['value']}"
        elif c == "fast-stage": v = f"FAST stage {r['valueCodeableConcept']['coding'][0]['code'][5:]}"
        elif c == "zbi22-total": v = f"ZBI-22 total {r['valueInteger']} for caregiver {r['focus'][0]['reference'].split('/')[1]}"
        elif c == "71971-6": v = f"PROMIS-10 physical health T-score {r['valueQuantity']['value']}"
        elif c == "promis10-gmh-t": v = f"PROMIS-10 mental health T-score {r['valueQuantity']['value']}"
        elif c in ("has-caregiver", "residence-type"): v = f"{LOCAL_DISP[c].split(' (')[0]}: {r['valueCodeableConcept']['coding'][0]['display'].lower()}"
        elif c == "guide-tier":
            resp = "respite eligible" if r["component"][0]["valueBoolean"] else "not respite eligible"
            v = f"Tier: {tier_text(r)}; {resp}"
            prior = [res.get(f"Observation/{e['id']}-tier") for e in encs_of(pid, res) if e["period"]["start"] < enc["period"]["start"]]
            prior = [t for t in prior if t]
            if prior and tier_text(prior[-1]) != tier_text(r): v += f" (changed from {tier_text(prior[-1])})"
            elif prior: v += " (unchanged)"
        else: v = c
        return f"{v} ({when}) for {who}", f"{rid}"
    if rt == "QuestionnaireResponse":
        qn = r["questionnaire"].rsplit("/", 1)[1]
        kind = {"zbi-22": "ZBI-22 item scores", "promis-10": "PROMIS-10 responses", "guide-caregiver-assessment": "GUIDE caregiver assessment", "guide-paaf": "PAAF submission"}[qn]
        by = r["author"]["reference"].split("/")[1]
        return f"{kind} from {by} ({when}) for {who}", f"{rid}"
    if rt == "Condition":
        code = r['code']['coding'][0]['code']
        if rid.endswith("-mci"): return f"Mild cognitive impairment ({code}), recorded when the diagnosis was revised, for {who}", rid
        if r["verificationStatus"]["coding"][0]["code"] == "refuted":
            return f"Dementia diagnosis ({code}), refuted after further diagnostic review, for {who}", rid
        return f"Dementia diagnosis ({code}) for {who}", rid
    if rt == "Provenance":
        if rid.endswith("-no-dementia-attestation"): return f"Clinician attestation that the patient no longer meets dementia criteria, for {who}", rid
        return f"Clinician attestation of the dementia diagnosis for {who}", rid
    if rt == "Consent":
        return (f"Caregiver consent to share their own data, for {who}" if "-data-" in rid else f"Consent to GUIDE alignment for {who}"), rid
    if rt == "CareTeam": return f"Care team (clinician, care navigator, caregivers) for {who}", rid
    if rt == "Coverage": return f"Original Medicare Parts A and B coverage for {who}", rid
    if rt == "Organization": return "Synthetic GUIDE participant program", "GUIDE participant"
    if rt == "Practitioner":
        return ("Synthetic attesting clinician" if "clinician" in rid else "Synthetic GUIDE care navigator"), rid
    return rid, rid

def main():
    res = {}
    for f in glob.glob("input/examples/*.json"):
        r = json.load(open(f)); res[f"{r['resourceType']}/{r['id']}"] = r
    lines = ["resources:"]
    groups = {}
    for key in sorted(res):
        r = res[key]; desc, name = describe(r, res)
        lines += [f"  {key}:", f"    name: {q(name)}", f"    description: {q(desc)}"]
        prof = (r.get("meta") or {}).get("profile", [None])[0]
        lines.append(f"    exampleCanonical: {prof}" if prof else "    exampleBoolean: true")
        pid = owner(r["id"]); groups.setdefault(pid or "shared", []).append(key)
    for f in glob.glob("input/resources/*.json"):
        r = json.load(open(f))
        lines += [f"  {r['resourceType']}/{r['id']}:", f"    name: {q(r['title'])}", f"    description: {q(r.get('description', r['title']))}"]
    lines.append("groups:")
    # conformance groups
    fsh = "".join(open(x).read() for x in glob.glob("input/fsh/*.fsh"))
    import re
    defs = re.findall(r"^(Profile|Extension|ValueSet|CodeSystem):\s*\S+\s*\nId:\s*(\S+)", fsh, re.M)
    conf = {"Profile": ("profiles", "Profiles", "GUIDE profiles on US Core 6.1.0"), "Extension": ("extensions", "Extensions", "GUIDE extensions"),
            "ValueSet": ("terminology", "Terminology", "Local code systems and value sets"), "CodeSystem": ("terminology", "Terminology", "Local code systems and value sets")}
    cg = {}
    for kind, rid in defs:
        gid, gname, gdesc = conf[kind]; rt = "StructureDefinition" if kind in ("Profile", "Extension") else kind
        cg.setdefault((gid, gname, gdesc), []).append(f"{rt}/{rid}")
    cg[("questionnaires", "Questionnaires", "ZBI-22 (scores only), PROMIS-10 (responses only), and the GUIDE caregiver assessment")] = \
        [f"Questionnaire/{json.load(open(f))['id']}" for f in sorted(glob.glob("input/resources/Questionnaire-*.json"))]
    cg[("mappings", "Mappings", "ConceptMaps from PAAF values and an example EHR flowsheet to the GUIDE model (decision 13)")] = \
        [f"ConceptMap/{i}" for i in re.findall(r"^Instance:\s*(\S+)\s*\nInstanceOf:\s*ConceptMap", fsh, re.M)]
    for (gid, gname, gdesc), keys in cg.items():
        lines += [f"  {gid}:", f"    name: {q(gname)}", f"    description: {q(gdesc)}", "    resources:"] + [f"      - {k}" for k in keys]
    lines += ["  shared:", '    name: "Shared examples"', '    description: "Participant organization, clinician, and care navigator"', "    resources:"] + [f"      - {k}" for k in groups.pop("shared")]
    for pid in [p["pid"] for p in g.P]:
        lines += [f"  persona-{pid}:", f"    name: {q('Persona ' + pid + ': ' + P[pid]['desc'])}", f"    description: {q('Synthetic example records for persona ' + pid)}", "    resources:"] + [f"      - {k}" for k in groups[pid]]
    cfg = open("sushi-config.yaml").read().split(MARK)[0]
    open("sushi-config.yaml", "w").write(cfg + MARK + " (written by describe.py; edit the script, not this block) ----\n" + "\n".join(lines) + "\n")
    print(f"{len(res)} examples described; {len(cg) + 1 + len(P)} groups")

if __name__ == "__main__":
    main()
