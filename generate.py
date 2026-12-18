"""
GUIDE Dementia Care FHIR Model (Unofficial Demonstration): synthetic data generator.

Independent work, not affiliated with or endorsed by CMS or HL7. All people,
identifiers, and addresses are synthetic.

Produces FHIR R4 (4.0.1) transaction Bundles, one per persona, plus a shared
bundle of conformance and organizational resources. Built against US Core 6.1.0.
"""
import json, csv, random, hashlib, os
from datetime import date

CANON = "https://annmiddleton.github.io/guide-dementia-fhir-demo"
LOCAL = f"{CANON}/CodeSystem/guide-local"
OUT = "synthetic"
random.seed(20261214)

LOINC = "http://loinc.org"
OBSCAT = "http://terminology.hl7.org/CodeSystem/observation-category"
ROLE = "http://terminology.hl7.org/CodeSystem/v3-RoleCode"
ICD10 = "http://hl7.org/fhir/sid/icd-10-cm"
MBI_SYS = "http://hl7.org/fhir/sid/us-mbi"
MRN_SYS = f"{CANON}/sid/mrn"
USC = "http://hl7.org/fhir/us/core/StructureDefinition/"

# ---------------------------------------------------------------- local codes
LOCAL_CODES = [
    # observation codes
    ("cdr-global", "Clinical Dementia Rating global score", "Global CDR (0, 0.5, 1, 2, 3). Panel LOINC 72088-8; global score LOINC not confirmed."),
    ("fast-stage", "Functional Assessment Staging Tool stage", "FAST stage 1 to 7 with substages 6a-6e, 7a-7f. No dedicated LOINC."),
    ("zbi22-total", "Zarit Burden Interview 22-item total score", "0 to 88. No LOINC found; pending a LOINC new-term request."),
    ("promis10-gmh-t", "PROMIS-10 Global Mental Health T-score", "LOINC code not confirmed; physical T-score uses LOINC 71971-6."),
    ("has-caregiver", "Caregiver status (PAAF has_pcg)", "Whether the patient has a caregiver."),
    ("residence-type", "Residence type (PAAF residence_type)", "Where the patient lives."),
    ("guide-tier", "GUIDE model tier", "Tier assigned from dementia stage, residence type, caregiver status, and primary caregiver burden (Payment Methodology Paper v3.0, Exhibit 5, effective July 1, 2026)."),
    ("respite-eligible", "GUIDE respite eligibility", "Moderate or high complexity dyad tier. The RCC tier is never respite eligible."),
    ("cg-assessment", "GUIDE caregiver assessment", "Caregiver assessment per RFA Appendix B, Section 1.2."),
    # tiers
    ("tier-low-dyad", "Low complexity dyad tier", "Mild dementia (CDR 0-1 or FAST 1-4), has caregiver, any ZBI."),
    ("tier-moderate-dyad", "Moderate complexity dyad tier", "Moderate or severe dementia, ZBI 0-60."),
    ("tier-high-dyad", "High complexity dyad tier", "Moderate or severe dementia, ZBI 61-88."),
    ("tier-low-individual", "Low complexity individual tier", "Mild dementia, no caregiver."),
    ("tier-modhigh-individual", "Moderate to high complexity individual tier", "Moderate or severe dementia, no caregiver."),
    ("tier-rcc", "RCC tier", "Resides in an approved residential care community; any dementia stage or caregiver strain. Not respite eligible."),
    ("tier-pending", "Tier pending", "Caregiver status undetermined; tier not yet assignable."),
    # assessment types (Encounter.type)
    ("assess-initial", "Initial comprehensive assessment", ""),
    ("assess-reassessment", "Reassessment", "A change in dementia stage or caregiver status or burden (accepted every 180 days), or in residence type (accepted every 30 days)."),
    ("assess-annual", "Annual comprehensive assessment", ""),
    ("assess-unalignment", "Unalignment", ""),
    # caregiver status values
    ("pcg-yes-multiple", "Yes, multiple caregivers", ""),
    ("pcg-yes-one", "Yes, one caregiver", ""),
    ("pcg-no", "No caregiver", ""),
    ("pcg-undetermined", "Caregiver status undetermined", ""),
    # residence values
    ("res-private", "Private residence", ""),
    ("res-rcc", "Residential care community (approved RCC partner)", "Assisted living, group home, adult family home, board and care, or similar, approved by CMS as a partner organization. RCC tier; no GUIDE respite."),
    ("res-memory-care", "Memory care unit", "Ineligible residence: 15-day transition, then unalignment."),
    ("res-nursing-home", "Long-term nursing home", "Stay of 101 days or more. Not eligible for GUIDE."),
    # roles and reasons
    ("caregiver", "Unpaid caregiver (GUIDE definition)", "Relative or unpaid nonrelative who assists with ADLs or IADLs."),
    ("reason-stage-change", "Change in dementia severity", ""),
    ("reason-caregiver-burden", "Change in caregiver burden (ZBI)", ""),
    ("reason-caregiver-loss", "Loss of caregiver", ""),
    ("reason-new-caregiver", "New primary caregiver", ""),
    ("reason-residence-change", "Change in residence type", "For example, a move to or from a residential care community."),
    # unalignment reasons (Payment Methodology Paper v3.0, Section 2.13)
    ("unalign-death", "Patient died", "Claims-based."),
    ("unalign-lost-parts-ab", "No longer enrolled in Medicare Parts A and B", "Claims-based."),
    ("unalign-ma-pace", "Enrolled in Medicare Advantage, a SNP, or PACE", "Claims-based."),
    ("unalign-not-primary-payer", "Medicare no longer the primary payer", "Claims-based."),
    ("unalign-hospice", "Enrolled in the Medicare hospice benefit", "Claims-based."),
    ("unalign-nursing-home", "Long-term nursing home resident (101+ days)", "Claims-based; a participant may also report a scheduled permanent move."),
    ("unalign-no-claims", "No GUIDE claims for 8 consecutive months", "Claims-based."),
    ("unalign-request", "Patient or caregiver requested to stop GUIDE services", "Participant-reported, within 15 business days. Includes choosing a different participant."),
    ("unalign-ineligible-residence", "Moved to an ineligible residence", "Participant-reported: memory care unit, or an RCC without an approved partner arrangement."),
    ("unalign-moved-out", "Moved out of the participant's service area", "Participant-reported."),
    ("unalign-no-dementia", "No longer has dementia", "Participant-reported, on written attestation from a dementia-proficient clinician."),
    ("dementia-attestation", "Clinician dementia attestation", "NIA-AA or DSM-5 criteria, or documented diagnosis."),
]
FAST_CODES = ["1", "2", "3", "4", "5", "6a", "6b", "6c", "6d", "6e", "7a", "7b", "7c", "7d", "7e", "7f"]


def cc(system, code, display=None, text=None):
    c = {"system": system, "code": code}
    if display: c["display"] = display
    out = {"coding": [c]}
    if text: out["text"] = text
    return out


def local(code):
    d = {k: v for k, v, _ in LOCAL_CODES}[code]
    return cc(LOCAL, code, d)


def ref(rtype, rid, display=None):
    r = {"reference": f"{rtype}/{rid}"}
    if display: r["display"] = display
    return r


def mbi(seed):
    h = hashlib.sha256(seed.encode()).digest()
    letters = "ACDEFGHJKMNPQRTUVWXY"
    digits = "0123456789"
    an = letters + digits
    pick = lambda pool, i: pool[h[i] % len(pool)]
    # Format: C A AN N A AN N A A N N  (first char 1-9)
    s = str(h[0] % 9 + 1) + pick(letters, 1) + pick(an, 2) + pick(digits, 3) + pick(letters, 4) + pick(an, 5) + pick(digits, 6) + pick(letters, 7) + pick(letters, 8) + pick(digits, 9) + pick(digits, 10)
    return s


# ---------------------------------------------------------------- shared resources
def shared_resources():
    res = []
    concepts = [{"code": c, "display": d, **({"definition": df} if df else {})} for c, d, df in LOCAL_CODES]
    concepts += [{"code": f"fast-{f}", "display": f"FAST stage {f}",
                  "property": [{"code": "rank", "valueInteger": i}]} for i, f in enumerate(FAST_CODES, 1)]
    res.append({
        "resourceType": "CodeSystem", "id": "guide-local", "url": LOCAL, "version": "0.1.0",
        "name": "GUIDELocalCodes", "title": "GUIDE Demo Local Codes (Unofficial)", "status": "draft",
        "experimental": True, "publisher": "Ann Middleton (independent; not CMS or HL7)",
        "description": "Temporary local codes for concepts with no standard code. Each should be retired when a standard code exists.",
        "caseSensitive": True, "content": "complete",
        "property": [{"code": "rank", "uri": f"{CANON}/CodeSystem/guide-local#rank", "type": "integer",
                      "description": "Ordinal position of a FAST stage, 1 (stage 1) to 16 (stage 7f), for sorting and progression analytics"}],
        "concept": concepts})
    res.append({
        "resourceType": "Organization", "id": "guide-participant", "meta": {"profile": [USC + "us-core-organization"]},
        "active": True, "name": "East Bay Memory Care Program (synthetic GUIDE participant)",
        "identifier": [{"system": "urn:oid:2.16.840.1.113883.4.4", "value": "00-0000000"},
                       {"system": "http://hl7.org/fhir/sid/us-npi", "value": "1999999984"}],
        "telecom": [{"system": "phone", "value": "510-555-0100"}],
        "address": [{"line": ["100 Example Way"], "city": "Berkeley", "state": "CA", "postalCode": "94704", "country": "US"}]})
    res.append({
        "resourceType": "Practitioner", "id": "clinician-1", "meta": {"profile": [USC + "us-core-practitioner"]},
        "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1999999976"}],
        "name": [{"family": "Okafor", "given": ["Renee"], "suffix": ["MD"]}]})
    res.append({
        "resourceType": "Practitioner", "id": "navigator-1", "meta": {"profile": [USC + "us-core-practitioner"]},
        "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1999999950"}],
        "name": [{"family": "Lindqvist", "given": ["Marco"]}]})
    # Questionnaires
    zbi_items = [{"linkId": f"zbi-{i}", "text": f"ZBI-22 item {i} (licensed text not reproduced)", "type": "integer"} for i in range(1, 23)]
    res.append({"resourceType": "Questionnaire", "id": "zbi-22", "url": f"{CANON}/Questionnaire/zbi-22", "version": "0.1.0",
                "name": "ZBI22Scores", "title": "Zarit Burden Interview, 22-item (scores only)", "status": "draft",
                "subjectType": ["Patient"],
                "description": "Shell for ZBI-22 item scores (0-4 each). Item text is copyrighted (Mapi Research Trust) and not reproduced.",
                "item": zbi_items})
    promis_items = [{"linkId": f"Global{i:02d}", "text": f"PROMIS-10 Global{i:02d} (see HealthMeasures for item text)", "type": "integer"} for i in range(1, 11)]
    res.append({"resourceType": "Questionnaire", "id": "promis-10", "url": f"{CANON}/Questionnaire/promis-10", "version": "0.1.0",
                "name": "PROMIS10Responses", "title": "PROMIS-10 Global Health (responses only)", "status": "draft",
                "subjectType": ["Patient"], "item": promis_items})
    res.append(caregiver_questionnaire())
    res.append(paaf_questionnaire())
    return res


# Which PAAF sections each submission carries (PMP v3.0, Exhibit 6). Keys: initial, residence, severity, caregiver, annual, unalignment
PAAF_SECTIONS = {
    "assessment": "all", "patient": "all", "clinician": "all",
    "residence": {"initial", "residence", "annual", "unalignment"},
    "staging": {"initial", "severity", "annual"},
    "caregiver": {"initial", "caregiver", "annual"},
    "promis": {"initial", "annual"},
}
REASON_KIND = {"reason-residence-change": "residence", "reason-stage-change": "severity",
               "reason-caregiver-burden": "caregiver", "reason-caregiver-loss": "caregiver", "reason-new-caregiver": "caregiver"}


def paaf_questionnaire():
    def opts(prefix):
        return [{"valueCoding": {"system": LOCAL, "code": c, "display": d}} for c, d, _ in LOCAL_CODES if c.startswith(prefix)]
    def it(link, text, typ, **kw):
        return {"linkId": link, "text": text, "type": typ, **kw}
    when = lambda cols: f" Submitted with: {cols}."
    groups = [
        it("assessment", "Assessment", "group", item=[
            it("assessment-type", "Assessment type", "choice", required=True, answerOption=opts("assess-")),
            it("assessment-date", "Assessment date (date the dementia staging tool was administered, for initial assessments)", "date", required=True),
            it("reassessment-reason", "Reassessment reason", "choice", answerOption=opts("reason-")),
            it("unalignment-reason", "Unalignment reason", "choice", answerOption=opts("unalign-"))]),
        it("patient", "Patient information." + when("every submission"), "group", item=[
            it("mbi", "Medicare Beneficiary Identifier", "string", required=True),
            it("family-name", "Last name", "string"), it("given-name", "First name", "string"),
            it("birth-date", "Date of birth", "date"), it("zip", "Residence ZIP code", "string")]),
        it("clinician", "Clinician information." + when("every submission"), "group", item=[
            it("clinician-npi", "Attesting clinician NPI (on the GUIDE Practitioner Roster)", "string", required=True),
            it("dementia-attestation", "Clinician attests the patient has dementia (NIA-AA or DSM-5 criteria, or a documented diagnosis)", "boolean")]),
        it("residence", "Residence." + when("initial, residence-change reassessment, annual, and unalignment"), "group", item=[
            it("eligible-residence-attestation", "Participant attests the patient lives in an eligible residence type", "boolean"),
            it("residence-type", "Residence type", "choice", answerOption=opts("res-")),
            it("rcc-partner-id", "RCC Partner ID (if the patient lives in an approved RCC)", "string")]),
        it("staging", "Dementia staging." + when("initial, severity reassessment, and annual"), "group", item=[
            it("staging-tool", "Staging tool", "choice", answerOption=[{"valueCoding": {"system": LOCAL, "code": c, "display": d}} for c, d, _ in LOCAL_CODES if c in ("cdr-global", "fast-stage")]),
            it("cdr-score", "CDR global score", "decimal"),
            it("fast-stage", "FAST stage", "choice", answerOption=[{"valueCoding": {"system": LOCAL, "code": f"fast-{f}", "display": f"FAST stage {f}"}} for f in FAST_CODES])]),
        it("caregiver", "Primary caregiver." + when("initial, caregiver reassessment, and annual"), "group", item=[
            it("has-pcg", "Caregiver status", "choice", answerOption=opts("pcg-")),
            it("pcg-family-name", "Primary caregiver last name", "string"), it("pcg-given-name", "Primary caregiver first name", "string"),
            it("pcg-relationship", "Relationship to patient", "coding", answerValueSet="http://terminology.hl7.org/ValueSet/v3-PersonalRelationshipRoleType"),
            it("zbi-items", "ZBI-22 item scores, primary caregiver (0 to 4 each; licensed item text not reproduced)", "group",
               item=[it(f"zbi-{i}", f"ZBI-22 item {i}", "integer") for i in range(1, 23)]),
            it("zbi-total", "ZBI-22 total (0 to 88)", "integer")]),
        it("promis", "PROMIS-10 Global Health." + when("initial and annual"), "group", item=[
            *[it(f"Global{i:02d}", f"PROMIS-10 Global{i:02d} response (item text at HealthMeasures)", "integer") for i in range(1, 11)],
            it("gph-t", "Global Physical Health T-score", "decimal"), it("gmh-t", "Global Mental Health T-score", "decimal")]),
    ]
    return {"resourceType": "Questionnaire", "id": "guide-paaf", "url": f"{CANON}/Questionnaire/guide-paaf", "version": "0.3.0",
            "name": "GUIDEPAAFIllustrative", "title": "GUIDE Patient Assessment and Alignment Form (illustrative)", "status": "draft",
            "experimental": True, "subjectType": ["Patient"],
            "description": ("An illustrative FHIR Questionnaire for the PAAF. CMS accepts PAAF data through FHIR endpoints as a "
                            "QuestionnaireResponse (Payment Methodology Paper v3.0, Section 2.7); its Questionnaire is in the GUIDE Manual "
                            "for ISP Users, available only to participants. Sections and submission rules follow the paper's Exhibit 6. "
                            "Item names here are not CMS's."),
            "item": groups}


def caregiver_questionnaire():
    def choice(link, text, opts):
        return {"linkId": link, "text": text, "type": "choice",
                "answerOption": [{"valueCoding": {"system": f"{CANON}/CodeSystem/cg-answers", "code": c, "display": d}} for c, d in opts]}
    scale = [("1", "1 (lowest)"), ("2", "2"), ("3", "3"), ("4", "4"), ("5", "5 (highest)")]
    groups = [
        ("ability", "Ability and willingness (RFA 1.2.1)", [
            choice("able", "Are you able to give the help this person needs right now?", [("yes", "Yes"), ("partly", "Partly"), ("no", "No")]),
            choice("willing", "Are you willing to keep giving this help?", [("yes", "Yes"), ("unsure", "Unsure"), ("no", "No")]),
            {"linkId": "hours", "text": "About how many hours a week do you spend helping?", "type": "integer"}]),
        ("tasks", "Caregiving tasks (2026 home health tool; JGIM 2026)", [
            {**choice("task-types", "Which kinds of help do you give?", [("adl", "Personal care"), ("iadl", "Household tasks and errands"), ("meds", "Medications"), ("health", "Appointments and talking with providers"), ("supervision", "Supervision and safety")]), "repeats": True},
            choice("coord-difficulty", "How hard is it to coordinate care or manage the move home after a hospital stay?", scale)]),
        ("knowledge", "Knowledge (RFA 1.2.2; 2024 panel)", [
            choice("dx-understanding", "How well do you understand the diagnosis and what to expect?", scale),
            choice("anosognosia", "Has anyone explained that the person may not recognize their own memory problems?", [("yes", "Yes"), ("no", "No")])]),
        ("supports", "Needs and social supports (RFA 1.2.2)", [
            choice("backup", "Is there someone you can call on if you need help or a break?", [("yes", "Yes"), ("no", "No")]),
            {"linkId": "respite-plan", "text": "If you had a few hours off from caregiving, how would you use them?", "type": "string"}]),
        ("wellbeing", "Well-being and stress (RFA 1.2.2)", [
            choice("own-health", "How would you rate your own health?", scale),
            choice("stress", "How stressful is caregiving for you right now?", scale),
            {"linkId": "other-challenges", "text": "What other challenges are you facing?", "type": "string"}]),
        ("preferences", "Learning and cultural preferences (2024 panel)", [
            {**choice("learning", "How do you prefer to learn new caregiving skills?", [("in-person", "In person"), ("video", "Video"), ("written", "Written materials"), ("group", "Group class")]), "repeats": True},
            {"linkId": "language", "text": "Preferred language for materials", "type": "string"}]),
    ]
    return {"resourceType": "Questionnaire", "id": "guide-caregiver-assessment", "url": f"{CANON}/Questionnaire/guide-caregiver-assessment",
            "version": "0.1.0", "name": "GUIDECaregiverAssessment", "title": "GUIDE Caregiver Assessment (demonstration)", "status": "draft",
            "subjectType": ["Patient"],
            "description": "Original items written for this demonstration. Domains follow GUIDE RFA Appendix B Section 1.2; items informed by Alzheimer's & Dementia 2024 (10.1002/alz.092990), Dementia 2026 (10.1177/14713012261456892), and JGIM 2026 (10.1007/s11606-026-10208-w). Not a validated instrument.",
            "item": [{"linkId": g, "text": t, "type": "group", "item": items} for g, t, items in groups]}


# ---------------------------------------------------------------- tier logic
def stage_level(tool, value):
    """'mild' (CDR 0-1, FAST 1-4) or 'modsev' (CDR 2-3, FAST 5-7), per PMP v3.0 Exhibit 5.
    Eligibility rests on a clinician's dementia attestation, not on the staging score."""
    if tool == "CDR":
        return "mild" if value <= 1 else "modsev"
    return "mild" if int(str(value)[0]) <= 4 else "modsev"


def assign_tier(tool, value, has_pcg, primary_zbi, residence="private"):
    if residence == "rcc": return "tier-rcc"
    lvl = stage_level(tool, value)
    if has_pcg == "undetermined": return "tier-pending"
    if has_pcg in ("yes-one", "yes-multiple"):
        if lvl == "mild": return "tier-low-dyad"
        return "tier-high-dyad" if primary_zbi >= 61 else "tier-moderate-dyad"
    return "tier-low-individual" if lvl == "mild" else "tier-modhigh-individual"


def respite_eligible(tier, residence=None):
    return tier in ("tier-moderate-dyad", "tier-high-dyad")


# Minimum days between accepted reassessments (PMP v3.0, Section 2.10)
MIN_DAYS = {"reason-residence-change": 30}
DEFAULT_MIN_DAYS = 180


def zbi_items(total):
    items = [0] * 22
    for _ in range(total):
        i = random.choice([k for k in range(22) if items[k] < 4])
        items[i] += 1
    return items


# ---------------------------------------------------------------- personas
# Each assessment: date, type, stage (tool, value), has_pcg, residence,
# zbi {caregiver_key: score}, primary (caregiver key), reason, promis (gph, gmh) or None, accepted
P = []

def persona(pid, name, gender, birth, desc, caregivers, assessments, expected, extra=None):
    P.append(dict(pid=pid, name=name, gender=gender, birth=birth, desc=desc, caregivers=caregivers,
                  assessments=assessments, expected=expected, extra=extra or {}))

def A(d, typ, tool, val, pcg, res="private", zbi=None, primary=None, reason=None, promis=None, unalign=None):
    return dict(date=d, type=typ, tool=tool, val=val, pcg=pcg, res=res, zbi=zbi or {}, primary=primary,
                reason=reason, promis=promis, unalign=unalign)

SP = dict(rel="SPS", reld="spouse")
persona("p01", ("Alvarez", "Rosa"), "female", "1945-03-12", "Mild dementia, one caregiver",
        {"cg1": dict(name=("Alvarez", "Tomas"), gender="male", birth="1943-07-01", **SP, lives_with=True, medicare=False)},
        [A("2025-09-02", "initial", "CDR", 1, "yes-one", zbi={"cg1": 25}, primary="cg1", promis=(44, 46))],
        dict(tier="tier-low-dyad", respite=False))
persona("p02", ("Chen", "Walter"), "male", "1941-11-30", "Mild dementia, strained caregiver",
        {"cg1": dict(name=("Chen", "Grace"), gender="female", birth="1972-02-14", rel="DAU", reld="natural daughter", lives_with=False, medicare=False)},
        [A("2025-09-10", "initial", "FAST", "4", "yes-one", zbi={"cg1": 70}, primary="cg1", promis=(41, 39))],
        dict(tier="tier-low-dyad", respite=False))
persona("p03", ("Okonkwo", "Beatrice"), "female", "1939-05-22", "Moderate dementia, moderate strain",
        {"cg1": dict(name=("Okonkwo", "David"), gender="male", birth="1968-09-09", rel="SON", reld="natural son", lives_with=True, medicare=False)},
        [A("2025-09-18", "initial", "CDR", 2, "yes-one", zbi={"cg1": 30}, primary="cg1", promis=(39, 42))],
        dict(tier="tier-moderate-dyad", respite=True))
persona("p04", ("Novak", "Henry"), "male", "1936-01-08", "Severe dementia, high strain",
        {"cg1": dict(name=("Novak", "Irene"), gender="female", birth="1940-04-17", **SP, lives_with=True, medicare=False)},
        [A("2025-09-25", "initial", "FAST", "7a", "yes-one", zbi={"cg1": 72}, primary="cg1", promis=(33, 36))],
        dict(tier="tier-high-dyad", respite=True))
persona("p05", ("Haddad", "Samir"), "male", "1942-06-03", "Two caregivers; spouse on Medicare",
        {"cg1": dict(name=("Haddad", "Leila"), gender="female", birth="1944-10-21", **SP, lives_with=True, medicare=True),
         "cg2": dict(name=("Haddad", "Nadia"), gender="female", birth="1975-01-30", rel="DAU", reld="natural daughter", lives_with=False, medicare=False)},
        [A("2025-10-01", "initial", "CDR", 2, "yes-multiple", zbi={"cg1": 65, "cg2": 38}, primary="cg1", promis=(38, 40))],
        dict(tier="tier-high-dyad", respite=True))
persona("p06", ("Brennan", "Margaret"), "female", "1944-08-19", "Mild dementia, lives alone",
        {}, [A("2025-10-06", "initial", "CDR", 1, "no", promis=(45, 44))],
        dict(tier="tier-low-individual", respite=False))
persona("p07", ("Tanaka", "Kenji"), "male", "1938-12-02", "Severe dementia, no caregiver found",
        {}, [A("2025-10-09", "initial", "FAST", "6c", "no", promis=(35, 37))],
        dict(tier="tier-modhigh-individual", respite=False))
persona("p08", ("Jackson", "Dolores"), "female", "1940-02-27", "Caregiver undetermined at intake",
        {}, [A("2025-10-14", "initial", "CDR", 2, "undetermined", promis=(40, 41))],
        dict(tier="tier-pending", respite=False))
persona("p09", ("Petrov", "Ivan"), "male", "1937-07-15", "Lives in an approved residential care community",
        {"cg1": dict(name=("Petrov", "Anna"), gender="female", birth="1966-03-03", rel="DAU", reld="natural daughter", lives_with=False, medicare=False)},
        [A("2026-08-03", "initial", "CDR", 2, "yes-one", res="rcc", zbi={"cg1": 65}, primary="cg1", promis=(37, 39))],
        dict(tier="tier-rcc", respite=False, note="RCC tier regardless of caregiver strain; no respite"))
persona("p10", ("Moreau", "Claire"), "female", "1941-04-04", "Strain rises at reassessment",
        {"cg1": dict(name=("Moreau", "Paul"), gender="male", birth="1939-11-11", **SP, lives_with=True, medicare=False)},
        [A("2025-09-15", "initial", "CDR", 2, "yes-one", zbi={"cg1": 40}, primary="cg1", promis=(40, 43)),
         A("2026-04-20", "reassessment", "CDR", 2, "yes-one", zbi={"cg1": 66}, primary="cg1", reason="reason-caregiver-burden")],
        dict(tier="tier-high-dyad", respite=True))
persona("p11", ("Singh", "Harjit"), "male", "1943-09-09", "Reassessment too soon",
        {"cg1": dict(name=("Singh", "Manpreet"), gender="female", birth="1946-05-05", **SP, lives_with=True, medicare=False)},
        [A("2025-10-01", "initial", "CDR", 2, "yes-one", zbi={"cg1": 35}, primary="cg1", promis=(41, 42)),
         A("2026-01-29", "reassessment", "CDR", 2, "yes-one", zbi={"cg1": 64}, primary="cg1", reason="reason-caregiver-burden")],
        dict(tier="tier-moderate-dyad", respite=True, note="Second assessment within 180 days; not accepted for re-tiering"))
persona("p12", ("Russo", "Angela"), "female", "1938-10-10", "Caregiver lost, no other caregiver",
        {"cg1": dict(name=("Russo", "Frank"), gender="male", birth="1936-06-06", **SP, lives_with=True, medicare=False, deceased="2026-05-02")},
        [A("2025-10-20", "initial", "CDR", 3, "yes-one", zbi={"cg1": 55}, primary="cg1", promis=(34, 36)),
         A("2026-06-10", "reassessment", "CDR", 3, "no", reason="reason-caregiver-loss")],
        dict(tier="tier-modhigh-individual", respite=False))
persona("p13", ("Kowalski", "Edward"), "male", "1946-01-21", "Diagnosis revised: no longer has dementia",
        {"cg1": dict(name=("Kowalski", "Maria"), gender="female", birth="1948-08-08", **SP, lives_with=True, medicare=False)},
        [A("2025-08-20", "initial", "CDR", 1, "yes-one", zbi={"cg1": 20}, primary="cg1", promis=(46, 47)),
         A("2025-10-08", "unalignment", "CDR", 0.5, "yes-one", primary="cg1", unalign="unalign-no-dementia")],
        dict(tier=None, respite=False, note="Unaligned: after further diagnostic review, the clinician attests mild cognitive impairment, not dementia"),
        extra=dict(revised_dx=("G31.84", "Mild cognitive impairment of uncertain or unknown etiology")))
persona("p14", ("Abara", "Joseph"), "male", "1935-03-30", "Nursing home admission",
        {"cg1": dict(name=("Abara", "Ngozi"), gender="female", birth="1938-12-12", **SP, lives_with=True, medicare=False)},
        [A("2025-11-03", "initial", "FAST", "6a", "yes-one", zbi={"cg1": 58}, primary="cg1", promis=(36, 38)),
         A("2026-07-01", "unalignment", "FAST", "6d", "yes-one", res="nursing-home", unalign="unalign-nursing-home")],
        dict(tier=None, respite=False, note="Unaligned"))
persona("p15", ("Whitfield", "George"), "male", "1937-02-14", "Caregiver and legal representative differ",
        {"cg1": dict(name=("Whitfield", "Ruth"), gender="female", birth="1939-09-19", **SP, lives_with=True, medicare=False),
         "rep": dict(name=("Whitfield", "Daniel"), gender="male", birth="1965-12-01", rel="HPOWATT", reld="healthcare power of attorney", lives_with=False, medicare=False, legal_rep=True, not_caregiver=True)},
        [A("2025-11-10", "initial", "CDR", 2, "yes-one", zbi={"cg1": 45}, primary="cg1", promis=(38, 41))],
        dict(tier="tier-moderate-dyad", respite=True))
persona("p16a", ("Lopez", "Carmen"), "female", "1944-05-05", "PROMIS-10 pair, maintained",
        {"cg1": dict(name=("Lopez", "Miguel"), gender="male", birth="1970-07-07", rel="SON", reld="natural son", lives_with=False, medicare=False)},
        [A("2025-09-10", "initial", "CDR", 1, "yes-one", zbi={"cg1": 22}, primary="cg1", promis=(42, 45)),
         A("2026-09-08", "annual", "CDR", 1, "yes-one", zbi={"cg1": 24}, primary="cg1", promis=(42, 45))],
        dict(tier="tier-low-dyad", respite=False, promis="maintained"))
persona("p16b", ("Nguyen", "Thanh"), "male", "1942-02-02", "PROMIS-10 pair, improved",
        {"cg1": dict(name=("Nguyen", "Lan"), gender="female", birth="1945-03-03", **SP, lives_with=True, medicare=False)},
        [A("2025-09-12", "initial", "CDR", 2, "yes-one", zbi={"cg1": 41}, primary="cg1", promis=(40, 43)),
         A("2026-09-14", "annual", "CDR", 2, "yes-one", zbi={"cg1": 37}, primary="cg1", promis=(44, 47))],
        dict(tier="tier-moderate-dyad", respite=True, promis="improved"))
persona("p16c", ("Harris", "Evelyn"), "female", "1940-06-06", "PROMIS-10 pair, second survey missing",
        {"cg1": dict(name=("Harris", "James"), gender="male", birth="1938-01-01", **SP, lives_with=True, medicare=False)},
        [A("2025-09-15", "initial", "CDR", 1, "yes-one", zbi={"cg1": 28}, primary="cg1", promis=(38, 41)),
         A("2026-09-16", "annual", "CDR", 1, "yes-one", zbi={"cg1": 30}, primary="cg1", promis=None)],
        dict(tier="tier-low-dyad", respite=False, promis="excluded"))
persona("p17", ("Ferreira", "Antonio"), "male", "1939-08-28", "Secondary caregiver becomes primary",
        {"cg1": dict(name=("Ferreira", "Lucia"), gender="female", birth="1941-04-14", **SP, lives_with=True, medicare=False, deceased="2026-04-20"),
         "cg2": dict(name=("Ferreira", "Sofia"), gender="female", birth="1971-10-10", rel="DAU", reld="natural daughter", lives_with=False, medicare=False)},
        [A("2025-09-05", "initial", "CDR", 2, "yes-multiple", zbi={"cg1": 50, "cg2": 48}, primary="cg1", promis=(39, 41)),
         A("2026-05-12", "reassessment", "CDR", 2, "yes-one", zbi={"cg2": 48}, primary="cg2", reason="reason-new-caregiver")],
        dict(tier="tier-moderate-dyad", respite=True))

persona("p18", ("Delgado", "Rosa Maria"), "female", "1940-09-12", "Moves into a residential care community",
        {"cg1": dict(name=("Delgado", "Elena"), gender="female", birth="1969-02-20", rel="DAU", reld="natural daughter", lives_with=True, medicare=False)},
        [A("2026-07-20", "initial", "FAST", "6b", "yes-one", zbi={"cg1": 52}, primary="cg1", promis=(37, 40)),
         A("2026-09-01", "reassessment", "FAST", "6b", "yes-one", res="rcc", primary="cg1", reason="reason-residence-change")],
        dict(tier="tier-rcc", respite=False, note="Residence change accepted after 43 days (30-day rule); respite ends"))
persona("p19", ("Yamamoto", "Hiroshi"), "male", "1936-04-02", "Moves into a memory care unit",
        {"cg1": dict(name=("Yamamoto", "Keiko"), gender="female", birth="1939-06-15", **SP, lives_with=True, medicare=False)},
        [A("2026-07-22", "initial", "FAST", "6d", "yes-one", zbi={"cg1": 58}, primary="cg1", promis=(34, 37)),
         A("2026-10-14", "unalignment", "FAST", "6d", "yes-one", res="memory-care", primary="cg1", unalign="unalign-ineligible-residence")],
        dict(tier=None, respite=False, note="Unaligned within the 15-day memory care transition period"))

STREETS = ["Ashby Ave", "Sacramento St", "Adeline St", "Shattuck Ave", "Alcatraz Ave", "Dwight Way", "Telegraph Ave", "Grove St"]
ZIPS = ["94702", "94703", "94705", "94608", "94609"]


def address(i):
    return {"use": "home", "line": [f"{100 + i * 37} {STREETS[i % len(STREETS)]}"], "city": "Berkeley", "state": "CA",
            "postalCode": ZIPS[i % len(ZIPS)], "country": "US"}


def race_eth(i):
    races = [("2106-3", "White"), ("2054-5", "Black or African American"), ("2028-9", "Asian"), ("2131-1", "Other Race")]
    eths = [("2135-2", "Hispanic or Latino"), ("2186-5", "Not Hispanic or Latino")]
    r = races[i % len(races)]; e = eths[i % 2]
    return [
        {"url": USC + "us-core-race", "extension": [
            {"url": "ombCategory", "valueCoding": {"system": "urn:oid:2.16.840.1.113883.6.238", "code": r[0], "display": r[1]}},
            {"url": "text", "valueString": r[1]}]},
        {"url": USC + "us-core-ethnicity", "extension": [
            {"url": "ombCategory", "valueCoding": {"system": "urn:oid:2.16.840.1.113883.6.238", "code": e[0], "display": e[1]}},
            {"url": "text", "valueString": e[1]}]}]


def obs(oid, pid, code, when, enc, value, category="survey", focus=None, performer=None, derived=None, components=None, profile=True):
    o = {"resourceType": "Observation", "id": oid, "status": "final",
         "category": [cc(OBSCAT, category, category.replace("-", " ").title())],
         "code": code, "subject": ref("Patient", pid), "encounter": ref("Encounter", enc), "effectiveDateTime": when}
    if profile:
        o["meta"] = {"profile": [USC + "us-core-observation-screening-assessment"]}
    o.update(value)
    if focus: o["focus"] = [focus]
    if performer: o["performer"] = [performer]
    if derived: o["derivedFrom"] = derived
    if components: o["component"] = components
    return o


def build_persona(idx, p):
    pid = p["pid"]; res = []
    fam, giv = p["name"]
    pat = {"resourceType": "Patient", "id": pid, "meta": {"profile": [USC + "us-core-patient"]},
           "extension": race_eth(idx),
           "identifier": [{"system": MRN_SYS, "value": f"MRN-{pid.upper()}"},
                          {"system": MBI_SYS, "value": mbi(pid)}],
           "name": [{"family": fam, "given": [giv]}], "gender": p["gender"], "birthDate": p["birth"],
           "address": [address(idx)], "telecom": [{"system": "phone", "value": f"510-555-{1000 + idx:04d}", "use": "home"}],
           "generalPractitioner": [ref("Practitioner", "clinician-1")]}
    res.append(pat)
    res.append({"resourceType": "Coverage", "id": f"{pid}-medicare", "status": "active",
                "type": cc("http://terminology.hl7.org/CodeSystem/v3-ActCode", "SUBSIDIZ", "subsidized health program", "Original Medicare Parts A and B"),
                "subscriberId": mbi(pid), "beneficiary": ref("Patient", pid),
                "relationship": cc("http://terminology.hl7.org/CodeSystem/subscriber-relationship", "self", "Self"),
                "payor": [{"display": "Centers for Medicare & Medicaid Services"}]})
    # dementia diagnosis + attestation
    dx = ("G30.9", "Alzheimer's disease, unspecified") if idx % 2 == 0 else ("F03.90", "Unspecified dementia, unspecified severity, without behavioral disturbance, psychotic disturbance, mood disturbance, and anxiety")
    first = p["assessments"][0]
    res.append({"resourceType": "Condition", "id": f"{pid}-dementia", "meta": {"profile": [USC + "us-core-condition-problems-health-concerns"]},
                "clinicalStatus": cc("http://terminology.hl7.org/CodeSystem/condition-clinical", "active"),
                "verificationStatus": cc("http://terminology.hl7.org/CodeSystem/condition-ver-status", "confirmed"),
                "category": [cc("http://terminology.hl7.org/CodeSystem/condition-category", "problem-list-item", "Problem List Item")],
                "code": cc(ICD10, dx[0], dx[1]), "subject": ref("Patient", pid), "recordedDate": first["date"]})
    res.append({"resourceType": "Provenance", "id": f"{pid}-attestation", "meta": {"profile": [USC + "us-core-provenance"]},
                "target": [ref("Condition", f"{pid}-dementia")], "recorded": f"{first['date']}T17:00:00-08:00",
                "activity": local("dementia-attestation"),
                "agent": [{"type": cc("http://terminology.hl7.org/CodeSystem/provenance-participant-type", "author", "Author"),
                           "who": ref("Practitioner", "clinician-1"), "onBehalfOf": ref("Organization", "guide-participant")}]})

    # diagnosis revised after review (decision record for "no longer has dementia" unalignment)
    if p["extra"].get("revised_dx"):
        last_a = p["assessments"][-1]
        cond = res[-2]
        cond["clinicalStatus"] = cc("http://terminology.hl7.org/CodeSystem/condition-clinical", "inactive")
        cond["verificationStatus"] = cc("http://terminology.hl7.org/CodeSystem/condition-ver-status", "refuted")
        cond["note"] = [{"text": "Diagnosis revised after further diagnostic review. The clinician attests the patient does not meet dementia criteria."}]
        code, disp = p["extra"]["revised_dx"]
        res.append({"resourceType": "Condition", "id": f"{pid}-mci", "meta": {"profile": [USC + "us-core-condition-problems-health-concerns"]},
                    "clinicalStatus": cc("http://terminology.hl7.org/CodeSystem/condition-clinical", "active"),
                    "verificationStatus": cc("http://terminology.hl7.org/CodeSystem/condition-ver-status", "confirmed"),
                    "category": [cc("http://terminology.hl7.org/CodeSystem/condition-category", "problem-list-item", "Problem List Item")],
                    "code": cc(ICD10, code, disp), "subject": ref("Patient", pid), "recordedDate": last_a["date"]})
        res.append({"resourceType": "Provenance", "id": f"{pid}-no-dementia-attestation", "meta": {"profile": [USC + "us-core-provenance"]},
                    "target": [ref("Condition", f"{pid}-dementia"), ref("Condition", f"{pid}-mci")], "recorded": f"{last_a['date']}T17:00:00-08:00",
                    "activity": local("dementia-attestation"),
                    "agent": [{"type": cc("http://terminology.hl7.org/CodeSystem/provenance-participant-type", "author", "Author"),
                               "who": ref("Practitioner", "clinician-1"), "onBehalfOf": ref("Organization", "guide-participant")}]})

    # caregivers / related persons
    cg_ids = {}
    for j, (key, c) in enumerate(p["caregivers"].items()):
        rid = f"{pid}-{key}"; cg_ids[key] = rid
        rel = [cc(ROLE, c["rel"], c["reld"])]
        if not c.get("not_caregiver"): rel.append(local("caregiver"))
        rp = {"resourceType": "RelatedPerson", "id": rid, "meta": {"profile": [USC + "us-core-relatedperson"]},
              "active": not c.get("deceased"), "patient": ref("Patient", pid), "relationship": rel,
              "name": [{"family": c["name"][0], "given": [c["name"][1]]}], "gender": c["gender"], "birthDate": c["birth"],
              "telecom": [{"system": "phone", "value": f"510-555-{2000 + idx * 10 + j:04d}"}],
              "address": [address(idx) if c["lives_with"] else address(idx + 3 + j)]}
        primary_key = first.get("primary")
        rp["extension"] = [
            {"url": f"{CANON}/StructureDefinition/primary-caregiver", "valueBoolean": key == primary_key},
            {"url": f"{CANON}/StructureDefinition/lives-with-patient", "valueBoolean": c["lives_with"]}]
        if c.get("deceased"):
            rp["period"] = {"end": c["deceased"]}
        if c.get("medicare"):
            rp["identifier"] = [{"system": MBI_SYS, "value": mbi(rid)}]
            # caregiver's own Patient record, linked (decision 4)
            res.append({"resourceType": "Patient", "id": f"{rid}-self", "meta": {"profile": [USC + "us-core-patient"]},
                        "identifier": [{"system": MBI_SYS, "value": mbi(rid)}],
                        "name": [{"family": c["name"][0], "given": [c["name"][1]]}], "gender": c["gender"], "birthDate": c["birth"],
                        "link": [{"other": ref("RelatedPerson", rid), "type": "seealso"}]})
        res.append(rp)

    # care team, episode of care, consents
    team = [{"role": [cc("http://snomed.info/sct", "309343006", "Physician")], "member": ref("Practitioner", "clinician-1")},
            {"role": [local("caregiver")], "member": ref("Practitioner", "navigator-1", "Care navigator")}]
    team[1]["role"] = [{"text": "Care navigator"}]
    for key, rid in cg_ids.items():
        c = p["caregivers"][key]
        if c.get("not_caregiver") or c.get("deceased"): continue
        team.append({"role": [local("caregiver")], "member": ref("RelatedPerson", rid)})
    res.append({"resourceType": "CareTeam", "id": f"{pid}-team", "meta": {"profile": [USC + "us-core-careteam"]},
                "status": "active", "subject": ref("Patient", pid), "participant": team,
                "managingOrganization": [ref("Organization", "guide-participant")]})
    last = p["assessments"][-1]
    unaligned = last["type"] == "unalignment"
    ep = {"resourceType": "EpisodeOfCare", "id": f"{pid}-alignment",
          "status": "finished" if unaligned else "active",
          "type": [{"text": "GUIDE model alignment"}],
          "patient": ref("Patient", pid), "managingOrganization": ref("Organization", "guide-participant"),
          "period": {"start": first["date"], **({"end": last["date"]} if unaligned else {})},
          "careManager": ref("Practitioner", "navigator-1"), "team": [ref("CareTeam", f"{pid}-team")]}
    if unaligned:
        ep["statusHistory"] = [{"status": "active", "period": {"start": first["date"], "end": last["date"]}}]
        ep["extension"] = [{"url": f"{CANON}/StructureDefinition/unalignment-reason", "valueCodeableConcept": local(last["unalign"])}]
    res.append(ep)
    legal_rep = next((rid for k, rid in cg_ids.items() if p["caregivers"][k].get("legal_rep")), None)
    res.append({"resourceType": "Consent", "id": f"{pid}-alignment-consent", "status": "active",
                "scope": cc("http://terminology.hl7.org/CodeSystem/consentscope", "treatment", "Treatment"),
                "category": [cc(LOINC, "59284-0", "Patient Consent")], "patient": ref("Patient", pid),
                "dateTime": f"{first['date']}T16:00:00-08:00",
                "performer": [ref("RelatedPerson", legal_rep) if legal_rep else ref("Patient", pid)],
                "organization": [ref("Organization", "guide-participant")],
                "policyRule": cc("http://terminology.hl7.org/CodeSystem/v3-ActCode", "OPTIN", "opt-in"),
                "provision": {"type": "permit", "purpose": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ActReason", "code": "TREAT"}]}})
    for key, rid in cg_ids.items():
        if p["caregivers"][key].get("not_caregiver"): continue
        res.append({"resourceType": "Consent", "id": f"{rid}-data-consent", "status": "active",
                    "scope": cc("http://terminology.hl7.org/CodeSystem/consentscope", "patient-privacy", "Privacy Consent"),
                    "category": [cc(LOINC, "59284-0", "Patient Consent")], "patient": ref("Patient", pid),
                    "dateTime": f"{first['date']}T16:05:00-08:00", "performer": [ref("RelatedPerson", rid)],
                    "organization": [ref("Organization", "guide-participant")],
                    "policyRule": cc("http://terminology.hl7.org/CodeSystem/v3-ActCode", "OPTIN", "opt-in"),
                    "provision": {"type": "permit", "actor": [{"role": cc("http://terminology.hl7.org/CodeSystem/v3-ParticipationType", "INF", "informant"), "reference": ref("RelatedPerson", rid)}]}})

    # assessments
    results = []
    last_accepted = None; current_tier = None; last_primary_zbi = None
    zbi_item_vals = {}; promis_vals = None
    for k, a in enumerate(p["assessments"], 1):
        enc = f"{pid}-enc{k}"; when = a["date"]
        e = {"resourceType": "Encounter", "id": enc, "meta": {"profile": [USC + "us-core-encounter"]}, "status": "finished",
             "class": {"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB", "display": "ambulatory"},
             "type": [local(f"assess-{a['type']}")], "subject": ref("Patient", pid),
             "participant": [{"individual": ref("Practitioner", "clinician-1")}],
             "period": {"start": f"{when}T09:00:00-08:00", "end": f"{when}T11:00:00-08:00"},
             "episodeOfCare": [ref("EpisodeOfCare", f"{pid}-alignment")], "serviceProvider": ref("Organization", "guide-participant")}
        if a["reason"]: e["reasonCode"] = [local(a["reason"])]
        if a["unalign"]: e["reasonCode"] = [local(a["unalign"])]
        res.append(e)
        # staging
        if a["tool"] == "CDR":
            st = obs(f"{enc}-stage", pid, local("cdr-global"), when, enc, {"valueQuantity": {"value": a["val"], "unit": "score", "system": "http://unitsofmeasure.org", "code": "1"}})
        else:
            st = obs(f"{enc}-stage", pid, local("fast-stage"), when, enc, {"valueCodeableConcept": cc(LOCAL, f"fast-{a['val']}", f"FAST stage {a['val']}")})
        st["performer"] = [ref("Practitioner", "clinician-1")]
        res.append(st)
        res.append(obs(f"{enc}-pcg", pid, local("has-caregiver"), when, enc, {"valueCodeableConcept": local(f"pcg-{a['pcg']}")}, category="social-history", performer=ref("Practitioner", "clinician-1"), profile=False))
        res.append(obs(f"{enc}-residence", pid, local("residence-type"), when, enc, {"valueCodeableConcept": local(f"res-{a['res']}")}, category="social-history", performer=ref("Practitioner", "clinician-1"), profile=False))
        zbi_obs = {}
        for key, score in a["zbi"].items():
            rid = cg_ids[key]; qr = f"{enc}-zbi-{key}"
            items = zbi_items(score); zbi_item_vals[key] = items
            res.append({"resourceType": "QuestionnaireResponse", "id": qr, "meta": {"profile": [USC + "us-core-questionnaireresponse"]},
                        "questionnaire": f"{CANON}/Questionnaire/zbi-22", "status": "completed", "subject": ref("Patient", pid),
                        "encounter": ref("Encounter", enc), "authored": f"{when}T10:00:00-08:00",
                        "author": ref("RelatedPerson", rid), "source": ref("RelatedPerson", rid),
                        "item": [{"linkId": f"zbi-{i + 1}", "answer": [{"valueInteger": v}]} for i, v in enumerate(items)]})
            oid = f"{enc}-zbi-{key}-total"; zbi_obs[key] = oid
            res.append(obs(oid, pid, local("zbi22-total"), when, enc, {"valueInteger": score},
                           focus=ref("RelatedPerson", rid), performer=ref("RelatedPerson", rid), derived=[ref("QuestionnaireResponse", qr)]))
        # caregiver assessment at initial for each active caregiver
        if a["type"] == "initial":
            for key, rid in cg_ids.items():
                c = p["caregivers"][key]
                if c.get("not_caregiver"): continue
                z = a["zbi"].get(key, 30)
                res.append({"resourceType": "QuestionnaireResponse", "id": f"{enc}-cga-{key}", "meta": {"profile": [USC + "us-core-questionnaireresponse"]},
                            "questionnaire": f"{CANON}/Questionnaire/guide-caregiver-assessment", "status": "completed",
                            "subject": ref("Patient", pid), "encounter": ref("Encounter", enc), "authored": f"{when}T10:30:00-08:00",
                            "author": ref("RelatedPerson", rid), "source": ref("RelatedPerson", rid),
                            "item": cga_answers(z, c)})
        # PROMIS-10
        if a["promis"]:
            gph, gmh = a["promis"]; qr = f"{enc}-promis"
            promis_vals = [random.randint(2, 4) for _ in range(10)]
            res.append({"resourceType": "QuestionnaireResponse", "id": qr, "meta": {"profile": [USC + "us-core-questionnaireresponse"]},
                        "questionnaire": f"{CANON}/Questionnaire/promis-10", "status": "completed", "subject": ref("Patient", pid),
                        "encounter": ref("Encounter", enc), "authored": f"{when}T09:30:00-08:00", "author": ref("Patient", pid), "source": ref("Patient", pid),
                        "item": [{"linkId": f"Global{i:02d}", "answer": [{"valueInteger": v}]} for i, v in enumerate(promis_vals, 1)]})
            res.append(obs(f"{enc}-promis-gph", pid, cc(LOINC, "71971-6", "PROMIS-10 Global Physical Health (GPH) score T-score"), when, enc,
                           {"valueQuantity": {"value": gph, "unit": "score", "system": "http://unitsofmeasure.org", "code": "1"}}, derived=[ref("QuestionnaireResponse", qr)], performer=ref("Patient", pid)))
            res.append(obs(f"{enc}-promis-gmh", pid, local("promis10-gmh-t"), when, enc,
                           {"valueQuantity": {"value": gmh, "unit": "score", "system": "http://unitsofmeasure.org", "code": "1"}}, derived=[ref("QuestionnaireResponse", qr)], performer=ref("Patient", pid)))
        # tier
        accepted = True
        if a["type"] == "reassessment" and last_accepted is not None:
            accepted = (date.fromisoformat(when) - date.fromisoformat(last_accepted)).days >= MIN_DAYS.get(a["reason"], DEFAULT_MIN_DAYS)
        primary_zbi = a["zbi"].get(a["primary"]) if a["primary"] else None
        if primary_zbi is None and a["primary"] and a["type"] == "reassessment":
            primary_zbi = last_primary_zbi  # residence-only reassessments carry no new ZBI
        if primary_zbi is not None: last_primary_zbi = primary_zbi
        tier = None if a["type"] == "unalignment" else assign_tier(a["tool"], a["val"], a["pcg"], primary_zbi, a["res"])
        if a["type"] != "unalignment" and accepted:
            current_tier = tier; last_accepted = when
            resp = respite_eligible(tier)
            derived = [ref("Observation", f"{enc}-stage"), ref("Observation", f"{enc}-pcg"), ref("Observation", f"{enc}-residence")]
            if a["primary"] in zbi_obs: derived.append(ref("Observation", zbi_obs[a["primary"]]))
            res.append(obs(f"{enc}-tier", pid, local("guide-tier"), when, enc, {"valueCodeableConcept": local(tier)}, category="survey",
                           derived=derived, profile=False, performer=ref("Practitioner", "clinician-1"),
                           components=[{"code": local("respite-eligible"), "valueBoolean": resp}]))
        if a["type"] == "unalignment":
            current_tier = None
        res.append(paaf_response(pid, idx, enc, a, p, cg_ids, zbi_item_vals, promis_vals if a["promis"] else None))
        results.append(dict(date=when, type=a["type"], accepted=accepted, tier=tier))
        # update primary flag on reassessment where primary changed
        if a["primary"] and a["primary"] != first.get("primary"):
            for r in res:
                if r["resourceType"] == "RelatedPerson" and r["id"] in cg_ids.values():
                    for ex in r["extension"]:
                        if ex["url"].endswith("primary-caregiver"):
                            ex["valueBoolean"] = (r["id"] == cg_ids[a["primary"]])
    final_resp = None
    if current_tier:
        final_resp = respite_eligible(current_tier)
    return res, dict(tier=current_tier, respite=bool(final_resp), steps=results)


def paaf_response(pid, idx, enc, a, p, cg_ids, zbi_vals, promis_vals):
    kind = {"reassessment": REASON_KIND.get(a["reason"], "caregiver")}.get(a["type"], a["type"])
    inc = lambda sec: PAAF_SECTIONS[sec] == "all" or kind in PAAF_SECTIONS[sec]
    lc = lambda code: {"valueCoding": {"system": LOCAL, "code": code, "display": {k: v for k, v, _ in LOCAL_CODES}.get(code, f"FAST stage {code[5:]}")}}
    fam, giv = p["name"]
    asm = [{"linkId": "assessment-type", "answer": [lc(f"assess-{a['type']}")]},
           {"linkId": "assessment-date", "answer": [{"valueDate": a["date"]}]}]
    if a["reason"]: asm.append({"linkId": "reassessment-reason", "answer": [lc(a["reason"])]})
    if a["unalign"]: asm.append({"linkId": "unalignment-reason", "answer": [lc(a["unalign"])]})
    items = [{"linkId": "assessment", "item": asm},
             {"linkId": "patient", "item": [{"linkId": "mbi", "answer": [{"valueString": mbi(pid)}]},
                                            {"linkId": "family-name", "answer": [{"valueString": fam}]},
                                            {"linkId": "given-name", "answer": [{"valueString": giv}]},
                                            {"linkId": "birth-date", "answer": [{"valueDate": p["birth"]}]},
                                            {"linkId": "zip", "answer": [{"valueString": address(idx)["postalCode"]}]}]},
             {"linkId": "clinician", "item": [{"linkId": "clinician-npi", "answer": [{"valueString": "1999999976"}]},
                                              {"linkId": "dementia-attestation", "answer": [{"valueBoolean": a["unalign"] != "unalign-no-dementia"}]}]}]
    if inc("residence"):
        r = [{"linkId": "eligible-residence-attestation", "answer": [{"valueBoolean": a["res"] in ("private", "rcc")}]},
             {"linkId": "residence-type", "answer": [lc(f"res-{a['res']}")]}]
        if a["res"] == "rcc": r.append({"linkId": "rcc-partner-id", "answer": [{"valueString": "RCC-DEMO-0001"}]})
        items.append({"linkId": "residence", "item": r})
    if inc("staging"):
        st = [{"linkId": "staging-tool", "answer": [lc("cdr-global" if a["tool"] == "CDR" else "fast-stage")]}]
        st.append({"linkId": "cdr-score", "answer": [{"valueDecimal": a["val"]}]} if a["tool"] == "CDR"
                  else {"linkId": "fast-stage", "answer": [lc(f"fast-{a['val']}")]})
        items.append({"linkId": "staging", "item": st})
    if inc("caregiver"):
        cg = [{"linkId": "has-pcg", "answer": [lc(f"pcg-{a['pcg']}")]}]
        key = a["primary"]
        if key and a["pcg"] in ("yes-one", "yes-multiple"):
            c = p["caregivers"][key]
            cg += [{"linkId": "pcg-family-name", "answer": [{"valueString": c["name"][0]}]},
                   {"linkId": "pcg-given-name", "answer": [{"valueString": c["name"][1]}]},
                   {"linkId": "pcg-relationship", "answer": [{"valueCoding": {"system": ROLE, "code": c["rel"], "display": c["reld"]}}]}]
            if key in a["zbi"]:
                cg += [{"linkId": "zbi-items", "item": [{"linkId": f"zbi-{i}", "answer": [{"valueInteger": v}]} for i, v in enumerate(zbi_vals[key], 1)]},
                       {"linkId": "zbi-total", "answer": [{"valueInteger": a["zbi"][key]}]}]
        items.append({"linkId": "caregiver", "item": cg})
    if inc("promis") and promis_vals:
        gph, gmh = a["promis"]
        items.append({"linkId": "promis", "item": [{"linkId": f"Global{i:02d}", "answer": [{"valueInteger": v}]} for i, v in enumerate(promis_vals, 1)]
                      + [{"linkId": "gph-t", "answer": [{"valueDecimal": gph}]}, {"linkId": "gmh-t", "answer": [{"valueDecimal": gmh}]}]})
    return {"resourceType": "QuestionnaireResponse", "id": f"{enc}-paaf", "meta": {"profile": [USC + "us-core-questionnaireresponse"]},
            "questionnaire": f"{CANON}/Questionnaire/guide-paaf", "status": "completed", "subject": ref("Patient", pid),
            "encounter": ref("Encounter", enc), "authored": f"{a['date']}T16:30:00-08:00",
            "author": ref("Practitioner", "clinician-1"), "item": items}


def cga_answers(z, c):
    sc = lambda v: {"valueCoding": {"system": f"{CANON}/CodeSystem/cg-answers", "code": str(v)}}
    yn = lambda b: {"valueCoding": {"system": f"{CANON}/CodeSystem/cg-answers", "code": "yes" if b else "no"}}
    stress = min(5, 1 + z // 18)
    return [
        {"linkId": "ability", "item": [
            {"linkId": "able", "answer": [{"valueCoding": {"system": f"{CANON}/CodeSystem/cg-answers", "code": "partly" if z > 50 else "yes"}}]},
            {"linkId": "willing", "answer": [{"valueCoding": {"system": f"{CANON}/CodeSystem/cg-answers", "code": "unsure" if z > 65 else "yes"}}]},
            {"linkId": "hours", "answer": [{"valueInteger": 20 + z // 2 if c["lives_with"] else 6 + z // 6}]}]},
        {"linkId": "tasks", "item": [
            {"linkId": "task-types", "answer": [{"valueCoding": {"system": f"{CANON}/CodeSystem/cg-answers", "code": t}} for t in (["adl", "iadl", "meds", "health", "supervision"] if c["lives_with"] else ["iadl", "health"])]},
            {"linkId": "coord-difficulty", "answer": [sc(min(5, 2 + z // 30))]}]},
        {"linkId": "knowledge", "item": [
            {"linkId": "dx-understanding", "answer": [sc(3)]},
            {"linkId": "anosognosia", "answer": [yn(False)]}]},
        {"linkId": "supports", "item": [
            {"linkId": "backup", "answer": [yn(z < 55)]},
            {"linkId": "respite-plan", "answer": [{"valueString": "Rest and keep my own medical appointments"}]}]},
        {"linkId": "wellbeing", "item": [
            {"linkId": "own-health", "answer": [sc(4 if z < 40 else 2)]},
            {"linkId": "stress", "answer": [sc(stress)]},
            {"linkId": "other-challenges", "answer": [{"valueString": "Night waking" if z > 50 else "None reported"}]}]},
        {"linkId": "preferences", "item": [
            {"linkId": "learning", "answer": [{"valueCoding": {"system": f"{CANON}/CodeSystem/cg-answers", "code": "in-person"}}]},
            {"linkId": "language", "answer": [{"valueString": "English"}]}]}]


def bundle(resources, bid):
    return {"resourceType": "Bundle", "id": bid, "type": "transaction",
            "entry": [{"fullUrl": f"{CANON}/fhir/{r['resourceType']}/{r['id']}", "resource": r,
                       "request": {"method": "PUT", "url": f"{r['resourceType']}/{r['id']}"}} for r in resources]}


def main():
    os.makedirs(f"{OUT}/bundles", exist_ok=True)
    os.makedirs(f"{OUT}/resources", exist_ok=True)
    shared = shared_resources()
    with open(f"{OUT}/bundles/00-shared.json", "w") as f:
        json.dump(bundle(shared, "shared"), f, indent=2)
    rows = []; all_res = list(shared)
    for i, p in enumerate(P, 1):
        res, got = build_persona(i, p)
        all_res += res
        with open(f"{OUT}/bundles/{p['pid']}.json", "w") as f:
            json.dump(bundle(res, p["pid"]), f, indent=2)
        rows.append(dict(persona=p["pid"], description=p["desc"], expected_tier=p["expected"]["tier"], computed_tier=got["tier"],
                         expected_respite=p["expected"]["respite"], computed_respite=got["respite"],
                         assessments="; ".join(f"{s['date']} {s['type']}{'' if s['accepted'] else ' (not accepted: too soon after the last accepted assessment)'}" for s in got["steps"]),
                         resources=len(res)))
    for r in all_res:
        with open(f"{OUT}/resources/{r['resourceType']}-{r['id']}.json", "w") as f:
            json.dump(r, f, indent=2)
    with open(f"{OUT}/personas.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    json.dump(rows, open(f"{OUT}/_results.json", "w"), indent=2)
    print(f"{len(P)} personas, {len(all_res)} resources")


if __name__ == "__main__":
    main()
