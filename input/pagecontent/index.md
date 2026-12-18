> **Unofficial demonstration.** This is an independent work by Ann Middleton. It is not affiliated with or endorsed by the Centers for Medicare & Medicaid Services (CMS) or HL7 International. All patients, caregivers, identifiers, and scores are synthetic. GUIDE (Guiding an Improved Dementia Experience) is a CMS Innovation Center model.

### Purpose

This implementation guide (IG) shows how the CMS GUIDE dementia care model's data can be represented in FHIR R4 on US Core 6.1.0: dementia staging, caregiver identification and burden, the six-tier assignment, respite eligibility, and the alignment period. CMS collects this data through the Patient Assessment and Alignment Form (PAAF), submitted through its Health Data Reporting application or through FHIR endpoints as a QuestionnaireResponse. CMS's Questionnaire for that route is available only to participants, so this IG publishes an [illustrative PAAF Questionnaire](Questionnaire-guide-paaf.html) and fills it from the IG's own resources.

The rules follow the GUIDE Payment Methodology Paper, version 3.0 (effective June 1, 2026; new tiers effective July 1, 2026), and are applied to all examples.

### How the pieces fit

| GUIDE concept | FHIR artifact |
| --- | --- |
| Person living with dementia | [GUIDE Patient](StructureDefinition-guide-patient.html) |
| Unpaid caregiver, primary or secondary | [GUIDE Caregiver](StructureDefinition-guide-caregiver.html) (RelatedPerson) |
| Each assessment (initial, reassessment, annual, unalignment) | [GUIDE Assessment Encounter](StructureDefinition-guide-assessment-encounter.html) |
| Alignment period and unalignment reason | [GUIDE Alignment](StructureDefinition-guide-alignment.html) (EpisodeOfCare) |
| CDR or FAST stage | [GUIDE Dementia Staging](StructureDefinition-guide-dementia-staging.html) |
| ZBI-22 item scores and total | [GUIDE ZBI-22 Response](StructureDefinition-guide-zbi-response.html) and [GUIDE Caregiver Burden](StructureDefinition-guide-caregiver-burden.html) |
| Caregiver assessment (RFA Appendix B, 1.2) | [GUIDE Caregiver Assessment Response](StructureDefinition-guide-caregiver-assessment-response.html) |
| PROMIS-10 T-scores (QoL-PLWD measure) | [GUIDE PROMIS-10 T-Score](StructureDefinition-guide-promis-score.html) |
| Caregiver status and residence | [GUIDE Caregiver Status](StructureDefinition-guide-caregiver-status.html), [GUIDE Residence Type](StructureDefinition-guide-residence-type.html) |
| Tier and respite eligibility | [GUIDE Tier](StructureDefinition-guide-tier.html) |
| PAAF submission to CMS | [PAAF Questionnaire](Questionnaire-guide-paaf.html) (illustrative), one QuestionnaireResponse per assessment |

### Tier rules (Payment Methodology Paper v3.0, Exhibit 5)

| Tier | Dementia stage | Caregiver strain | Respite |
| --- | --- | --- | --- |
| Low complexity dyad | Mild (CDR 0 to 1 or FAST 1 to 4) | Any ZBI-22 (0 to 88) | No |
| Moderate complexity dyad | Moderate or severe (CDR 2 to 3 or FAST 5 to 7) | Primary caregiver ZBI-22 0 to 60 | Yes |
| High complexity dyad | Moderate or severe | Primary caregiver ZBI-22 61 to 88 | Yes |
| Low complexity individual | Mild | No caregiver | No |
| Moderate to high complexity individual | Moderate or severe | No caregiver | No |
| RCC | Any stage, living in an approved residential care community | Any, if applicable | No |

Eligibility rests on a clinician's dementia attestation, not on the staging score; a patient is unaligned only when a clinician attests they no longer have dementia. Memory care units and long-term nursing homes (101 or more days) are ineligible residences. CMS accepts reassessment data every 180 days for a change in dementia stage or caregiver status or burden, and every 30 days for a change in residence type. The PY 2026 respite cap is $2,625 per patient.

### Licensed instruments

The Zarit Burden Interview (Mapi Research Trust), CDR, FAST, and MoCA are copyrighted. This IG stores item numbers and scores only, never question text. PROMIS-10 item text is likewise not reproduced.

### Sources

- [GUIDE Request for Applications (November 2023)](https://www.cms.gov/files/document/guide-rfa.pdf)
- GUIDE Payment Methodology Paper, version 3.0 (June 2026), on the [GUIDE model page](https://www.cms.gov/priorities/innovation/innovation-models/guide)
- [GUIDE Performance Measurement Manual v3.0 (May 2026)](https://www.cms.gov/priorities/innovation/files/guide-performance-msr-manual.pdf)
- [GUIDE model page](https://www.cms.gov/priorities/innovation/innovation-models/guide)
- [US Core 6.1.0](https://hl7.org/fhir/us/core/STU6.1/)
- [PACIO Cognitive Status IG](https://hl7.org/fhir/us/pacio-cs/)

### Intellectual property statements

{% include ip-statements.xhtml %}

### Dependencies

{% include dependency-table.xhtml %}

### Globals

{% include globals-table.xhtml %}

### Cross-version analysis

{% include cross-version-analysis.xhtml %}
