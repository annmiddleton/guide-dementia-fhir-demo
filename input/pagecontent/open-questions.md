This guide documents each [build decision](decisions.html) for standardizing caregiver data and fitting it into the patient record. This page lists what is still open: where CMS guidance is still being developed or is not public, and where the model itself has gaps.

### Where CMS guidance is not public or still developing

| Topic | Status | How this guide handles it |
| --- | --- | --- |
| PAAF value codes | The PAAF template is shared only with GUIDE participants, through GUIDE Connect. | Field names come from a vendor's public field list. Values are labeled placeholders on the [Mappings](mappings.html) page, to replace with the real codes. |
| CMS FHIR API for the PAAF | GUIDE's Performance Measurement Manual (June 2026) lets participants with FHIR-enabled EHRs submit the PAAF through an optional FHIR-based API. Its profiles and value sets are not posted publicly. | Local codes fill the gaps and are treated as temporary. Once CMS's value sets are visible, they replace the local codes and the maps are retargeted (decision 13). |
| Caregiver assessment tool | The RFA lists the domains to assess (Appendix B, 1.2) but names no instrument. | The guide's caregiver assessment Questionnaire is drafted from those domains and published research, kept separate from the ZBI-22 (decision 12). |
| Caregiver strain as a performance measure | CMS has signaled it plans to add reduced caregiver strain as a performance metric in later model years ([Health Affairs Forefront, 2025](https://www.healthaffairs.org/doi/full/10.1377/forefront.20250507.319777)). No definition is published. | Every caregiver's ZBI-22 is stored with dates, so a change measure could be calculated once defined. |

### Open questions in the model

| Question | Detail | Where to see it |
| --- | --- | --- |
| Correction or real change? | A rescored stage and true improvement both end with the same unalignment code, so the data cannot tell an intake correction from a change in the patient. | Persona p13 on the [Synthetic Personas](personas.html) page |
| Missing reason codes | No reassessment reason for a change in residence. No unalignment reason for death or beneficiary choice. | Unmatched rows on the [Mappings](mappings.html) page |
| Fields not modeled yet | Referral source, caregiver race and ethnicity, and how long someone has been caregiving. Model ID and entity ID are also not modeled. | PAAF fields table on the [Mappings](mappings.html) page |
| Values that need a person's judgment | A paid aide listed as the support person (GUIDE caregivers are unpaid), a short-term rehab stay (not the usual residence), and a FAST stage without its substage. | Example EHR flowsheet map on the [Mappings](mappings.html) page |
| Licensed instruments | The ZBI-22 and CDR are stored as scores and item numbers only. Anyone using the guide needs their own license to show the questions. | [Home](index.html), Licensed instruments |
| Building on related standards | The [SDOH Clinical Care IG](https://hl7.org/fhir/us/sdoh-clinicalcare/) (Gravity Project) focuses on social needs, and the [PACIO Transitions of Care IG](https://hl7.org/fhir/us/pacio-toc/) on post-acute transitions. Caregiving sits next to both. Gravity's pattern of screening, health concern, goal, and intervention offers a model for caregiver strain (ZBI-22 score, high strain, respite goal, respite referral), and PACIO's work on functional needs connects to the help caregivers provide. This guide doesn't model either connection, since the GUIDE model team is expected to define how caregiver strain is reported. | Not modeled |
| US Core version | The guide uses US Core 6.1.0, which implements USCDI v3, rather than the newest release. Moving up depends on what certified EHRs and CMS-aligned networks support. | Decision 9 |

Questions and suggestions are welcome as GitHub issues on the [source repository](https://github.com/annmiddleton/guide-dementia-fhir-demo).
