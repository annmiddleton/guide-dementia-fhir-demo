"""Writes the decision 13 mappings: source code systems, ConceptMaps (FSH), and the Mappings page.

Source values are ILLUSTRATIVE. The real PAAF template is on GUIDE Connect (participants only),
and the EHR flowsheet is invented. Every target is checked against the IG's own codes.
"""
import generate as g

CANON = g.CANON
LOCAL = f"{CANON}/CodeSystem/guide-local"
ROLE = "http://terminology.hl7.org/CodeSystem/v3-RoleCode"
LOCAL_CODES = {c for c, _, _ in g.LOCAL_CODES} | {f"fast-{f}" for f in g.FAST_CODES}
ROLE_CODES = {"SPS": "spouse", "CHILD": "child", "FAMMEMB": "family member", "FRND": "unrelated friend", "NBOR": "neighbor"}

# field: (title, [(code, display, target_system, target_code or None, equivalence, comment)])
PAAF = {
    "has_pcg": ("Caregiver status", [
        ("1", "Yes, one caregiver", LOCAL, "pcg-yes-one", "equivalent", ""),
        ("2", "Yes, multiple caregivers", LOCAL, "pcg-yes-multiple", "equivalent", ""),
        ("0", "No", LOCAL, "pcg-no", "equivalent", ""),
        ("9", "Undetermined", LOCAL, "pcg-undetermined", "equivalent", "Tier stays pending until resolved."),
    ]),
    "residence_type": ("Residence type", [
        ("1", "Private residence", LOCAL, "res-private", "equivalent", ""),
        ("2", "Residential care community (approved RCC partner)", LOCAL, "res-rcc", "equivalent", "RCC tier, any stage; no GUIDE respite (PMP v3.0)."),
        ("3", "Memory care unit", LOCAL, "res-memory-care", "equivalent", "Ineligible residence: 15-day transition, then unalignment."),
        ("4", "Long-term nursing home", LOCAL, "res-nursing-home", "equivalent", "Stay of 101 days or more. Not eligible; triggers unalignment."),
        ("8", "Other", None, None, "unmatched", "No GUIDE category. Follow up before tiering."),
    ]),
    "assessment_type": ("Assessment type", [
        ("1", "Initial assessment", LOCAL, "assess-initial", "equivalent", ""),
        ("2", "Reassessment", LOCAL, "assess-reassessment", "equivalent", ""),
        ("3", "Unalignment", LOCAL, "assess-unalignment", "equivalent", ""),
    ]),
    "reassessment_reason": ("Reassessment reason", [
        ("1", "Change in dementia stage", LOCAL, "reason-stage-change", "equivalent", ""),
        ("2", "Change in caregiver burden", LOCAL, "reason-caregiver-burden", "equivalent", ""),
        ("3", "Change in caregiver", LOCAL, "reason-new-caregiver", "narrower", "Source covers loss or replacement; target is a new primary caregiver only. If no caregiver remains, use reason-caregiver-loss."),
        ("4", "Change in residence type", LOCAL, "reason-residence-change", "equivalent", "Accepted every 30 days; stage and caregiver changes every 180 days."),
    ]),
    "unalignment_reason": ("Unalignment reason", [
        ("1", "Patient died", LOCAL, "unalign-death", "equivalent", ""),
        ("2", "Enrolled in hospice", LOCAL, "unalign-hospice", "equivalent", ""),
        ("3", "Long-term nursing home", LOCAL, "unalign-nursing-home", "equivalent", ""),
        ("4", "Enrolled in Medicare Advantage or PACE", LOCAL, "unalign-ma-pace", "equivalent", ""),
        ("5", "Patient or caregiver request", LOCAL, "unalign-request", "equivalent", "Includes choosing a different GUIDE participant."),
        ("6", "Ineligible residence", LOCAL, "unalign-ineligible-residence", "equivalent", "Memory care unit, or an RCC without an approved partner arrangement."),
        ("7", "Moved out of service area", LOCAL, "unalign-moved-out", "equivalent", ""),
        ("8", "No longer has dementia", LOCAL, "unalign-no-dementia", "equivalent", "Requires a clinician's written attestation (persona p13)."),
        ("9", "CDR under 1 or FAST under 4 (from one vendor's field list)", LOCAL, "unalign-no-dementia", "inexact", "CMS v3.0 unaligns on a clinician's attestation, not a score. CDR 0.5 and FAST 1 to 3 still fall in the low complexity tier."),
    ]),
    "staging_tool": ("Staging instrument", [
        ("1", "CDR", LOCAL, "cdr-global", "equivalent", "Score carried as a number in valueQuantity."),
        ("2", "FAST", LOCAL, "fast-stage", "equivalent", "Stage carried as a code in valueCodeableConcept."),
    ]),
    "pcg_relationship": ("Caregiver relationship", [
        ("1", "Spouse or partner", ROLE, "SPS", "narrower", "SPS is spouse; a partner who is not a spouse maps less exactly."),
        ("2", "Adult child", ROLE, "CHILD", "equivalent", ""),
        ("3", "Other relative", ROLE, "FAMMEMB", "equivalent", ""),
        ("4", "Friend", ROLE, "FRND", "equivalent", ""),
        ("5", "Neighbor", ROLE, "NBOR", "equivalent", ""),
    ]),
}

# Example EHR flowsheet rows (invented): row id -> (row name, [(value, display, target_system, target, equivalence, comment)])
EHR = {
    "FS-210": ("Primary support person", [
        ("SPOUSE", "Spouse", LOCAL, "pcg-yes-one", "inexact", "Confirms a caregiver exists; count all caregivers before choosing one or multiple."),
        ("ADULT-CHILD", "Adult child", LOCAL, "pcg-yes-one", "inexact", "Same as above."),
        ("PAID-AIDE", "Paid home aide", None, None, "unmatched", "GUIDE caregivers are unpaid, so a paid aide is not a caregiver. Ask about unpaid help."),
        ("NONE", "None", LOCAL, "pcg-no", "equivalent", ""),
        ("UNKNOWN", "Unknown", LOCAL, "pcg-undetermined", "equivalent", ""),
    ]),
    "FS-220": ("Lives in", [
        ("HOME", "Home", LOCAL, "res-private", "equivalent", ""),
        ("HOME-FAMILY", "Home with family", LOCAL, "res-private", "wider", "Private residence also covers living alone."),
        ("ALF", "Assisted living facility", LOCAL, "res-rcc", "narrower", "Only if the facility is an approved RCC partner. Otherwise a 60-day transition, then unalignment."),
        ("MCU", "Memory care unit", LOCAL, "res-memory-care", "equivalent", "Ineligible residence: 15-day transition, then unalignment."),
        ("SNF-LTC", "Skilled nursing, long-term", LOCAL, "res-nursing-home", "equivalent", ""),
        ("SNF-REHAB", "Skilled nursing, short-term rehab", None, None, "unmatched", "A short stay is not the usual residence. Record where the patient will live after discharge."),
    ]),
    "FS-230": ("FAST stage", [(v, f"FAST {v}", LOCAL, f"fast-{v}", "equivalent", "") for v in g.FAST_CODES] + [
        ("6", "FAST 6 (no substage)", LOCAL, "fast-6a", "narrower", "Substage missing. Stage 6 is enough for the tier (moderate or severe), but ask for the substage."),
    ]),
}

# PAAF field -> where it lives in this IG, as built (checked against input/examples)
PROF = lambda pid, label: f"[{label}](StructureDefinition-{pid}.html)"
PAAF_FIELDS = [
    ("model_id, entity_id, tin", "Organization.identifier", "Partly", "TIN and NPI are in the example. Model ID and entity ID are not modeled."),
    ("assessment_date, assessment_type, reassessment_reason", PROF("guide-assessment-encounter", "GUIDE Assessment Encounter") + ": period, type, reasonCode", "Yes", "Values mapped below."),
    ("un_effective_date, unalignment_reason", PROF("guide-alignment", "GUIDE Alignment") + " (EpisodeOfCare): status, period.end, unalignment-reason extension", "Yes", "The unalignment Encounter also carries the reason. Values mapped below."),
    ("initial_patient, pt_referral_source", "(none)", "No", "Referral is not modeled. A ServiceRequest would carry it."),
    ("first_name to date_of_birth, address, phone", PROF("guide-patient", "GUIDE Patient") + ": name, birthDate, address, telecom", "Yes", ""),
    ("mbi, medicaid_id", PROF("guide-patient", "GUIDE Patient") + ": identifier", "Partly", "MBI has its own identifier slice. A Medicaid ID would be another identifier; none in the examples."),
    ("patient_pcp, pcp names and phone", "Patient.generalPractitioner to Practitioner", "Yes", ""),
    ("residence_type, not_nursing_home", PROF("guide-residence-type", "GUIDE Residence Type") + " (Observation)", "Yes", "Approved RCCs get the RCC tier and no respite; memory care units are ineligible. Values mapped below."),
    ("eligible residence attestation, RCC Partner ID (PMP v3.0)", "[PAAF Questionnaire](Questionnaire-guide-paaf.html) only", "Partly", "Carried in the PAAF response; not modeled as separate resources."),
    ("staging_tool, staging_score", PROF("guide-dementia-staging", "GUIDE Dementia Staging") + " (Observation)", "Yes", "CDR as a number, FAST as a code with substages."),
    ("PROMIS_10_score and items", "QuestionnaireResponse and " + PROF("guide-promis-score", "GUIDE PROMIS-10 T-Score"), "Yes", "Collected at initial and annual assessments; item text not reproduced."),
    ("has_pcg", PROF("guide-caregiver-status", "GUIDE Caregiver Status") + " (Observation), plus one " + PROF("guide-caregiver", "GUIDE Caregiver") + " per caregiver", "Yes", "Undetermined keeps the tier pending. Values mapped below."),
    ("pcg name, address, phone, date_of_birth, sex", PROF("guide-caregiver", "GUIDE Caregiver") + " (RelatedPerson)", "Yes", ""),
    ("pcg race, ethnicity", "(none)", "No", "US Core defines race and ethnicity extensions for Patient, not RelatedPerson. Not modeled."),
    ("pcg_relationship", "RelatedPerson.relationship", "Yes", "HL7 RoleCode plus a local caregiver code. Values mapped below."),
    ("pcg_residence", "lives-with-patient extension", "Yes", ""),
    ("pcg_medicare_status, pcg_mbi", "RelatedPerson.identifier (MBI), and the caregiver's own Patient record linked with Patient.link", "Yes", "Persona p05."),
    ("pcg_role_years, pcg_role_months", "(none)", "No", "Caregiving duration is not modeled. RelatedPerson.period.end records a caregiver's death (p12, p17)."),
    ("zbi_score and items", PROF("guide-zbi-response", "GUIDE ZBI-22 Response") + " and " + PROF("guide-caregiver-burden", "GUIDE Caregiver Burden"), "Yes", "Every caregiver gets a ZBI-22; only the primary caregiver's score goes on the PAAF. Item text not reproduced."),
    ("clinician_attestation, clinician names, npi", "Provenance (agent: Practitioner) and Condition.verificationStatus", "Yes", ""),
]

def check():
    errs = []
    for maps in (PAAF, EHR):
        for f, (_, rows) in maps.items():
            for code, disp, sys, tgt, eq, cmt in rows:
                if tgt is None and eq != "unmatched": errs.append(f"{f} {code}: no target but not unmatched")
                if sys == LOCAL and tgt not in LOCAL_CODES: errs.append(f"{f} {code}: {tgt} not in guide-local")
                if sys == ROLE and tgt not in ROLE_CODES: errs.append(f"{f} {code}: {tgt} not a known RoleCode")
                if eq == "unmatched" and not cmt: errs.append(f"{f} {code}: unmatched needs a comment")
    assert not errs, "\n".join(errs)

def esc(s): return s.replace('\\', '\\\\').replace('"', '\\"')

def cs_fsh(name, cid, title, desc, maps, prefix):
    out = [f"CodeSystem: {name}", f"Id: {cid}", f'Title: "{title}"', f'Description: "{esc(desc)}"',
           "* ^experimental = true", "* ^caseSensitive = true", "* ^content = #complete"]
    for f, (ftitle, rows) in maps.items():
        for code, disp, *_ in rows:
            out.append(f'* #{prefix(f, code)} "{esc(ftitle + ": " + disp)}"')
    return "\n".join(out)

def cm_fsh(cid, title, desc, src, maps, prefix):
    out = [f"Instance: {cid}", "InstanceOf: ConceptMap", "Usage: #definition",
           f'* url = "{CANON}/ConceptMap/{cid}"', f'* name = "{"".join(w.capitalize() for w in cid.split("-"))}"',
           f'* title = "{title}"', "* status = #draft", "* experimental = true", f'* description = "{esc(desc)}"']
    groups = {}
    for f, (_, rows) in maps.items():
        for row in rows:
            groups.setdefault(row[2] or LOCAL, []).append((f, row))
    for gi, (tsys, items) in enumerate(groups.items()):
        out += [f'* group[{gi}].source = "{src}"', f'* group[{gi}].target = "{tsys}"']
        for ei, (f, (code, disp, sys, tgt, eq, cmt)) in enumerate(items):
            p = f"* group[{gi}].element[{ei}]"
            out += [f"{p}.code = #{prefix(f, code)}", f'{p}.display = "{esc(maps[f][0] + ": " + disp)}"']
            if tgt: out.append(f"{p}.target[0].code = #{tgt}")
            out.append(f"{p}.target[0].equivalence = #{eq}")
            if cmt: out.append(f'{p}.target[0].comment = "{esc(cmt)}"')
    return "\n".join(out)

def tdisp(sys, tgt):
    if not tgt: return "(no match)"
    return f"`{tgt}` (RoleCode)" if sys == ROLE else f"`{tgt}`"

def page():
    L = ["The IG's decision 13 asks for standard codes first, local codes only for gaps, and published ConceptMaps from source data to the model. This page shows where each PAAF field lives in the IG, then two value maps.",
         "",
         "**The source values are illustrative.** The PAAF field names come from a vendor's public field list, but CMS publishes the PAAF template only to participants, on GUIDE Connect. The numeric values below are placeholders to swap for the real ones. The EHR flowsheet is invented to show common translation problems.",
         "",
         "Each row states how well the source matches the target: **equivalent** (same meaning), **wider** (the target covers more), **narrower** (the target covers less, so some source records need review), **inexact** (overlapping), or **unmatched**. **Unmatched** rows are the point: they show where source data cannot be moved without a person's judgment, or where the model needs a new code.",
         "",
         "### PAAF fields in the model", "",
         "Where each PAAF field lives in this guide. Field names come from a vendor's public field list. **Partly** and **No** rows are not fully modeled yet.", "",
         "| PAAF fields | Where it lives | Modeled | Note |", "| --- | --- | --- | --- |"] + \
        [f"| {f} | {w} | {m} | {n} |" for f, w, m, n in PAAF_FIELDS] + ["",
         "### PAAF values to GUIDE model", "",
         "[ConceptMap: PAAF to GUIDE](ConceptMap-paaf-to-guide.html)", "",
         "| PAAF field | Value | Meaning | Maps to | Match | Note |", "| --- | --- | --- | --- | --- | --- |"]
    for f, (_, rows) in PAAF.items():
        for code, disp, sys, tgt, eq, cmt in rows:
            L.append(f"| {f} | {code} | {disp} | {tdisp(sys, tgt)} | {eq} | {cmt} |")
    L += ["", "### Example EHR flowsheet to GUIDE model", "", "[ConceptMap: EHR flowsheet to GUIDE](ConceptMap-ehr-flowsheet-to-guide.html)", "",
          "FAST stages with a substage map one to one and are left out of this table.", "",
          "| Flowsheet row | Value | Maps to | Match | Note |", "| --- | --- | --- | --- | --- |"]
    for f, (fname, rows) in EHR.items():
        for code, disp, sys, tgt, eq, cmt in rows:
            if f == "FS-230" and eq == "equivalent": continue
            L.append(f"| {f} {fname} | {disp} | {tdisp(sys, tgt)} | {eq} | {cmt} |")
    L += ["", "### The PAAF as a FHIR Questionnaire", "",
          "CMS accepts PAAF data through FHIR endpoints as a QuestionnaireResponse (Payment Methodology Paper v3.0, Section 2.7). Its Questionnaire is in the GUIDE Manual for ISP Users, which only participants can see. This IG publishes an [illustrative PAAF Questionnaire](Questionnaire-guide-paaf.html) and fills one response per assessment from the IG's own resources, so each submission shows exactly which records it came from.", "",
          "| PAAF section | Filled from | Submitted with (PMP Exhibit 6) |", "| --- | --- | --- |",
          "| Assessment | Encounter type, date, and reasonCode | Every submission |",
          "| Patient | Patient name, birth date, MBI, ZIP | Every submission |",
          "| Clinician | Practitioner NPI; dementia attestation Provenance | Every submission |",
          "| Residence | Residence type Observation | Initial, residence-change reassessment, annual, unalignment |",
          "| Dementia staging | Staging Observation (CDR or FAST) | Initial, severity reassessment, annual |",
          "| Primary caregiver | Caregiver status Observation, primary caregiver RelatedPerson, their ZBI-22 response and total | Initial, caregiver reassessment, annual |",
          "| PROMIS-10 | PROMIS-10 response and T-score Observations | Initial, annual |", "",
          "Only the primary caregiver's ZBI-22 goes on the PAAF. Scores for other caregivers stay in the IG's records (decision 2).",
          "", "### Gaps these maps found", "",
          "- A diagnosis revised to mild cognitive impairment and a patient whose dementia truly improved would both end with `unalign-no-dementia`. The attestation and the refuted Condition record the difference (persona p13), but the reason code alone does not.",
          "- Not modeled: referral source, caregiver race and ethnicity, and how long the caregiver has been caregiving.",
          "", "When CMS publishes its FHIR API value sets, they replace the local codes, and these maps are updated to target them."]
    return "\n".join(L) + "\n"

def main():
    check()
    paaf_cs = f"{CANON}/CodeSystem/paaf-values-illustrative"
    ehr_cs = f"{CANON}/CodeSystem/ehr-flowsheet-example"
    pp = lambda f, c: f"{f}.{c}"
    ep = lambda f, c: f"{f}.{c}"
    fsh = ["// Written by conceptmaps.py. Edit the script, not this file.", "",
           cs_fsh("PAAFValuesIllustrative", "paaf-values-illustrative", "PAAF Flat-File Values (Illustrative)",
                  "Illustrative PAAF field values, coded as field.value. CMS publishes the real PAAF template only to GUIDE participants; replace these with its values.", PAAF, pp), "",
           cs_fsh("EHRFlowsheetExample", "ehr-flowsheet-example", "Example EHR Flowsheet Values",
                  "Invented EHR flowsheet rows and values, coded as row.value, used to show translation into the GUIDE model.", EHR, ep), "",
           cm_fsh("paaf-to-guide", "PAAF to GUIDE", "Maps illustrative PAAF flat-file values to the GUIDE model's codes, using HL7 RoleCode for caregiver relationship.", paaf_cs, PAAF, pp), "",
           cm_fsh("ehr-flowsheet-to-guide", "EHR Flowsheet to GUIDE", "Maps an invented EHR flowsheet to the GUIDE model's codes, including values that cannot be mapped without follow-up.", ehr_cs, EHR, ep), ""]
    open("input/fsh/mappings.fsh", "w").write("\n".join(fsh))
    open("input/pagecontent/mappings.md", "w").write(page())
    n = sum(len(r) for m in (PAAF, EHR) for _, r in m.values())
    un = sum(1 for m in (PAAF, EHR) for _, r in m.values() for x in r if x[4] == "unmatched")
    print(f"mappings OK: {n} source values, {un} unmatched")

if __name__ == "__main__":
    main()
