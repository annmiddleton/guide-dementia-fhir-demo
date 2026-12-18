The IG's decision 13 asks for standard codes first, local codes only for gaps, and published ConceptMaps from source data to the model. This page shows where each PAAF field lives in the IG, then two value maps.

**The source values are illustrative.** The PAAF field names come from a vendor's public field list, but CMS publishes the PAAF template only to participants, on GUIDE Connect. The numeric values below are placeholders to swap for the real ones. The EHR flowsheet is invented to show common translation problems.

Each row states how well the source matches the target: **equivalent** (same meaning), **wider** (the target covers more), **narrower** (the target covers less, so some source records need review), **inexact** (overlapping), or **unmatched**. **Unmatched** rows are the point: they show where source data cannot be moved without a person's judgment, or where the model needs a new code.

### PAAF fields in the model

Where each PAAF field lives in this guide. Field names come from a vendor's public field list. **Partly** and **No** rows are not fully modeled yet.

| PAAF fields | Where it lives | Modeled | Note |
| --- | --- | --- | --- |
| model_id, entity_id, tin | Organization.identifier | Partly | TIN and NPI are in the example. Model ID and entity ID are not modeled. |
| assessment_date, assessment_type, reassessment_reason | [GUIDE Assessment Encounter](StructureDefinition-guide-assessment-encounter.html): period, type, reasonCode | Yes | Values mapped below. |
| un_effective_date, unalignment_reason | [GUIDE Alignment](StructureDefinition-guide-alignment.html) (EpisodeOfCare): status, period.end, unalignment-reason extension | Yes | The unalignment Encounter also carries the reason. Values mapped below. |
| initial_patient, pt_referral_source | (none) | No | Referral is not modeled. A ServiceRequest would carry it. |
| first_name to date_of_birth, address, phone | [GUIDE Patient](StructureDefinition-guide-patient.html): name, birthDate, address, telecom | Yes |  |
| mbi, medicaid_id | [GUIDE Patient](StructureDefinition-guide-patient.html): identifier | Partly | MBI has its own identifier slice. A Medicaid ID would be another identifier; none in the examples. |
| patient_pcp, pcp names and phone | Patient.generalPractitioner to Practitioner | Yes |  |
| residence_type, not_nursing_home | [GUIDE Residence Type](StructureDefinition-guide-residence-type.html) (Observation) | Yes | Approved RCCs get the RCC tier and no respite; memory care units are ineligible. Values mapped below. |
| eligible residence attestation, RCC Partner ID (PMP v3.0) | [PAAF Questionnaire](Questionnaire-guide-paaf.html) only | Partly | Carried in the PAAF response; not modeled as separate resources. |
| staging_tool, staging_score | [GUIDE Dementia Staging](StructureDefinition-guide-dementia-staging.html) (Observation) | Yes | CDR as a number, FAST as a code with substages. |
| PROMIS_10_score and items | QuestionnaireResponse and [GUIDE PROMIS-10 T-Score](StructureDefinition-guide-promis-score.html) | Yes | Collected at initial and annual assessments; item text not reproduced. |
| has_pcg | [GUIDE Caregiver Status](StructureDefinition-guide-caregiver-status.html) (Observation), plus one [GUIDE Caregiver](StructureDefinition-guide-caregiver.html) per caregiver | Yes | Undetermined keeps the tier pending. Values mapped below. |
| pcg name, address, phone, date_of_birth, sex | [GUIDE Caregiver](StructureDefinition-guide-caregiver.html) (RelatedPerson) | Yes |  |
| pcg race, ethnicity | (none) | No | US Core defines race and ethnicity extensions for Patient, not RelatedPerson. Not modeled. |
| pcg_relationship | RelatedPerson.relationship | Yes | HL7 RoleCode plus a local caregiver code. Values mapped below. |
| pcg_residence | lives-with-patient extension | Yes |  |
| pcg_medicare_status, pcg_mbi | RelatedPerson.identifier (MBI), and the caregiver's own Patient record linked with Patient.link | Yes | Persona p05. |
| pcg_role_years, pcg_role_months | (none) | No | Caregiving duration is not modeled. RelatedPerson.period.end records a caregiver's death (p12, p17). |
| zbi_score and items | [GUIDE ZBI-22 Response](StructureDefinition-guide-zbi-response.html) and [GUIDE Caregiver Burden](StructureDefinition-guide-caregiver-burden.html) | Yes | Every caregiver gets a ZBI-22; only the primary caregiver's score goes on the PAAF. Item text not reproduced. |
| clinician_attestation, clinician names, npi | Provenance (agent: Practitioner) and Condition.verificationStatus | Yes |  |

### PAAF values to GUIDE model

[ConceptMap: PAAF to GUIDE](ConceptMap-paaf-to-guide.html)

| PAAF field | Value | Meaning | Maps to | Match | Note |
| --- | --- | --- | --- | --- | --- |
| has_pcg | 1 | Yes, one caregiver | `pcg-yes-one` | equivalent |  |
| has_pcg | 2 | Yes, multiple caregivers | `pcg-yes-multiple` | equivalent |  |
| has_pcg | 0 | No | `pcg-no` | equivalent |  |
| has_pcg | 9 | Undetermined | `pcg-undetermined` | equivalent | Tier stays pending until resolved. |
| residence_type | 1 | Private residence | `res-private` | equivalent |  |
| residence_type | 2 | Residential care community (approved RCC partner) | `res-rcc` | equivalent | RCC tier, any stage; no GUIDE respite (PMP v3.0). |
| residence_type | 3 | Memory care unit | `res-memory-care` | equivalent | Ineligible residence: 15-day transition, then unalignment. |
| residence_type | 4 | Long-term nursing home | `res-nursing-home` | equivalent | Stay of 101 days or more. Not eligible; triggers unalignment. |
| residence_type | 8 | Other | (no match) | unmatched | No GUIDE category. Follow up before tiering. |
| assessment_type | 1 | Initial assessment | `assess-initial` | equivalent |  |
| assessment_type | 2 | Reassessment | `assess-reassessment` | equivalent |  |
| assessment_type | 3 | Unalignment | `assess-unalignment` | equivalent |  |
| reassessment_reason | 1 | Change in dementia stage | `reason-stage-change` | equivalent |  |
| reassessment_reason | 2 | Change in caregiver burden | `reason-caregiver-burden` | equivalent |  |
| reassessment_reason | 3 | Change in caregiver | `reason-new-caregiver` | narrower | Source covers loss or replacement; target is a new primary caregiver only. If no caregiver remains, use reason-caregiver-loss. |
| reassessment_reason | 4 | Change in residence type | `reason-residence-change` | equivalent | Accepted every 30 days; stage and caregiver changes every 180 days. |
| unalignment_reason | 1 | Patient died | `unalign-death` | equivalent |  |
| unalignment_reason | 2 | Enrolled in hospice | `unalign-hospice` | equivalent |  |
| unalignment_reason | 3 | Long-term nursing home | `unalign-nursing-home` | equivalent |  |
| unalignment_reason | 4 | Enrolled in Medicare Advantage or PACE | `unalign-ma-pace` | equivalent |  |
| unalignment_reason | 5 | Patient or caregiver request | `unalign-request` | equivalent | Includes choosing a different GUIDE participant. |
| unalignment_reason | 6 | Ineligible residence | `unalign-ineligible-residence` | equivalent | Memory care unit, or an RCC without an approved partner arrangement. |
| unalignment_reason | 7 | Moved out of service area | `unalign-moved-out` | equivalent |  |
| unalignment_reason | 8 | No longer has dementia | `unalign-no-dementia` | equivalent | Requires a clinician's written attestation (persona p13). |
| unalignment_reason | 9 | CDR under 1 or FAST under 4 (from one vendor's field list) | `unalign-no-dementia` | inexact | CMS v3.0 unaligns on a clinician's attestation, not a score. CDR 0.5 and FAST 1 to 3 still fall in the low complexity tier. |
| staging_tool | 1 | CDR | `cdr-global` | equivalent | Score carried as a number in valueQuantity. |
| staging_tool | 2 | FAST | `fast-stage` | equivalent | Stage carried as a code in valueCodeableConcept. |
| pcg_relationship | 1 | Spouse or partner | `SPS` (RoleCode) | narrower | SPS is spouse; a partner who is not a spouse maps less exactly. |
| pcg_relationship | 2 | Adult child | `CHILD` (RoleCode) | equivalent |  |
| pcg_relationship | 3 | Other relative | `FAMMEMB` (RoleCode) | equivalent |  |
| pcg_relationship | 4 | Friend | `FRND` (RoleCode) | equivalent |  |
| pcg_relationship | 5 | Neighbor | `NBOR` (RoleCode) | equivalent |  |

### Example EHR flowsheet to GUIDE model

[ConceptMap: EHR flowsheet to GUIDE](ConceptMap-ehr-flowsheet-to-guide.html)

FAST stages with a substage map one to one and are left out of this table.

| Flowsheet row | Value | Maps to | Match | Note |
| --- | --- | --- | --- | --- |
| FS-210 Primary support person | Spouse | `pcg-yes-one` | inexact | Confirms a caregiver exists; count all caregivers before choosing one or multiple. |
| FS-210 Primary support person | Adult child | `pcg-yes-one` | inexact | Same as above. |
| FS-210 Primary support person | Paid home aide | (no match) | unmatched | GUIDE caregivers are unpaid, so a paid aide is not a caregiver. Ask about unpaid help. |
| FS-210 Primary support person | None | `pcg-no` | equivalent |  |
| FS-210 Primary support person | Unknown | `pcg-undetermined` | equivalent |  |
| FS-220 Lives in | Home | `res-private` | equivalent |  |
| FS-220 Lives in | Home with family | `res-private` | wider | Private residence also covers living alone. |
| FS-220 Lives in | Assisted living facility | `res-rcc` | narrower | Only if the facility is an approved RCC partner. Otherwise a 60-day transition, then unalignment. |
| FS-220 Lives in | Memory care unit | `res-memory-care` | equivalent | Ineligible residence: 15-day transition, then unalignment. |
| FS-220 Lives in | Skilled nursing, long-term | `res-nursing-home` | equivalent |  |
| FS-220 Lives in | Skilled nursing, short-term rehab | (no match) | unmatched | A short stay is not the usual residence. Record where the patient will live after discharge. |
| FS-230 FAST stage | FAST 6 (no substage) | `fast-6a` | narrower | Substage missing. Stage 6 is enough for the tier (moderate or severe), but ask for the substage. |

### The PAAF as a FHIR Questionnaire

CMS accepts PAAF data through FHIR endpoints as a QuestionnaireResponse (Payment Methodology Paper v3.0, Section 2.7). Its Questionnaire is in the GUIDE Manual for ISP Users, which only participants can see. This IG publishes an [illustrative PAAF Questionnaire](Questionnaire-guide-paaf.html) and fills one response per assessment from the IG's own resources, so each submission shows exactly which records it came from.

| PAAF section | Filled from | Submitted with (PMP Exhibit 6) |
| --- | --- | --- |
| Assessment | Encounter type, date, and reasonCode | Every submission |
| Patient | Patient name, birth date, MBI, ZIP | Every submission |
| Clinician | Practitioner NPI; dementia attestation Provenance | Every submission |
| Residence | Residence type Observation | Initial, residence-change reassessment, annual, unalignment |
| Dementia staging | Staging Observation (CDR or FAST) | Initial, severity reassessment, annual |
| Primary caregiver | Caregiver status Observation, primary caregiver RelatedPerson, their ZBI-22 response and total | Initial, caregiver reassessment, annual |
| PROMIS-10 | PROMIS-10 response and T-score Observations | Initial, annual |

Only the primary caregiver's ZBI-22 goes on the PAAF. Scores for other caregivers stay in the IG's records (decision 2).

### Gaps these maps found

- A diagnosis revised to mild cognitive impairment and a patient whose dementia truly improved would both end with `unalign-no-dementia`. The attestation and the refuted Condition record the difference (persona p13), but the reason code alone does not.
- Not modeled: referral source, caregiver race and ethnicity, and how long the caregiver has been caregiving.

When CMS publishes its FHIR API value sets, they replace the local codes, and these maps are updated to target them.
