This IG documents each [build decision](decisions.html) for standardizing caregiver data and fitting it into the patient record. This page lists what is still open: where CMS guidance is still being developed or is not public, and where the model itself has gaps. It reflects the GUIDE Payment Methodology Paper, version 3.0 (June 2026), and was last updated December 17, 2026.

### Where CMS guidance is not public or still developing

| Topic | Status | How this IG handles it |
| --- | --- | --- |
| PAAF value codes | The PAAF template is shared only with GUIDE participants, through GUIDE Connect. | PAAF sections follow Exhibit 6 of the Payment Methodology Paper, and field names come from a vendor's public field list. Values are labeled placeholders on the [Mappings](mappings.html) page, to replace with the real codes. |
| CMS FHIR route for the PAAF | The Payment Methodology Paper v3.0 (Section 2.7) says PAAF data can go to CMS through FHIR endpoints as a QuestionnaireResponse. CMS's Questionnaire is in the GUIDE Manual for ISP Users, available only to participants. | An [illustrative PAAF Questionnaire](Questionnaire-guide-paaf.html), filled once per assessment from the IG's resources. When CMS's Questionnaire is visible, its items replace these and the local codes are retargeted (decision 13). |
| Caregiver assessment tool | The RFA lists the domains to assess (Appendix B, 1.2) but names no instrument. | The IG's caregiver assessment Questionnaire is drafted from those domains and published research, kept separate from the ZBI-22 (decision 12). |
| Caregiver strain as a performance measure | The Caregiver-Reported Impact in Dementia (CID) measure, built from the ZBI-22, starts counting toward payment adjustments in PY 2026 (from -1% to +3%). Its benchmark has not been published. | Every caregiver's ZBI-22 is stored with dates; the primary caregiver's goes on the PAAF. |
| Respite coordination with Medicaid | For dual-eligible patients, GUIDE respite must add to, not duplicate, Medicaid respite, and the same unit can't be billed to both. Participants coordinate with the Medicaid plan's case manager (Payment Methodology Paper v3.0, Section 5.1). | Not modeled. No data standard links GUIDE respite to a Medicaid respite benefit such as Medi-Cal's Caregiver Respite. |

### Open questions in the model

| Question | Detail | Where to see it |
| --- | --- | --- |
| Correction or real change? | A diagnosis revised to mild cognitive impairment and a dementia that truly improved would both end with "no longer has dementia." The refuted Condition and the clinician's attestation record the difference, but the reason code alone does not. | Persona p13 on the [Synthetic Personas](personas.html) page |
| RCCs without an approved partner arrangement | A move to an RCC that isn't an approved partner starts a 60-day transition before unalignment. The IG's examples assume RCCs are approved. | Assisted living row of the EHR flowsheet map on the [Mappings](mappings.html) page |
| Fields not modeled yet | Referral source, caregiver race and ethnicity, and how long someone has been caregiving. Model ID and entity ID are also not modeled. | PAAF fields table on the [Mappings](mappings.html) page |
| Values that need a person's judgment | A paid aide listed as the support person (GUIDE caregivers are unpaid), a short-term rehab stay (not the usual residence), and a FAST stage without its substage. | Example EHR flowsheet map on the [Mappings](mappings.html) page |
| Licensed instruments | The ZBI-22 and CDR are stored as scores and item numbers only. Anyone using the IG needs their own license to show the questions. | [Home](index.html), Licensed instruments |
| Building on related standards | The [SDOH Clinical Care IG](https://hl7.org/fhir/us/sdoh-clinicalcare/) (Gravity Project) focuses on social needs, and the [PACIO Transitions of Care IG](https://hl7.org/fhir/us/pacio-toc/) on post-acute transitions. Caregiving sits next to both. Gravity's pattern of screening, health concern, goal, and intervention offers a model for caregiver strain (ZBI-22 score, high strain, respite goal, respite referral), and PACIO's work on functional needs connects to the help caregivers provide. GUIDE reports caregiver strain as a ZBI-22 score on the PAAF, which feeds the CID measure. Whether strain should also travel as a health concern with a goal and referral, so other care teams can act on it, is open. This IG doesn't model that. | Not modeled |
| US Core version | The IG uses US Core 6.1.0, which implements USCDI v3, rather than the newest release. Moving up depends on what certified EHRs and CMS-aligned networks support. | Decision 9 |

Questions and suggestions are welcome as GitHub issues on the [source repository](https://github.com/annmiddleton/guide-dementia-fhir-demo).
