> **Unofficial demonstration.** This is an independent work by Ann Middleton. It is not affiliated with or endorsed by the Centers for Medicare & Medicaid Services (CMS) or HL7 International. All patients, caregivers, identifiers, and scores are synthetic. GUIDE (Guiding an Improved Dementia Experience) is a CMS Innovation Center model.

### Purpose

This guide shows how the CMS GUIDE dementia care model's data can be represented in FHIR R4 on US Core 6.1.0: dementia staging, caregiver identification and burden, the five-tier assignment, respite eligibility, and the alignment period. CMS collects this data through the Patient Assessment and Alignment Form (PAAF), submitted through its Health Data Reporting application or, for FHIR-enabled EHRs, a FHIR-based API. CMS's own API profiles are not public, so this guide is a model to align with them once they are.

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

### Tier rules (RFA Table 2)

| Tier | Dementia stage | Caregiver strain |
| --- | --- | --- |
| Low complexity dyad | Mild (CDR 1 or FAST 4) | Any |
| Moderate complexity dyad | Moderate or severe (CDR 2 to 3 or FAST 5 to 7) | ZBI-22 0 to 60 |
| High complexity dyad | Moderate or severe | ZBI-22 61 to 88 |
| Low complexity individual | Mild | No caregiver |
| Moderate to high complexity individual | Moderate or severe | No caregiver |

Respite is available only in the moderate and high complexity dyad tiers, and not for patients in residential care communities. CMS accepts reassessment data for re-tiering once every 180 days.

### Licensed instruments

The Zarit Burden Interview (Mapi Research Trust), CDR, FAST, and MoCA are copyrighted. This guide stores item numbers and scores only, never question text. PROMIS-10 item text is likewise not reproduced.

### Sources

- [GUIDE Request for Applications (November 2023)](https://www.cms.gov/files/document/guide-rfa.pdf)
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
