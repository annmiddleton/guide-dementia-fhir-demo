All 14 build decisions were confirmed on December 15, 2026. Version 0.3.0 (December 17, 2026) updated decisions 5, 6, and 13 to the GUIDE Payment Methodology Paper, version 3.0.

| # | Decision | Resolution |
| --- | --- | --- |
| 1 | Where caregiver scores sit | Observation.subject is the patient; focus and performer are the caregiver (RelatedPerson). R4 does not allow a RelatedPerson as Observation.subject. |
| 2 | Primary and secondary caregivers | Every caregiver gets a ZBI-22, since a secondary caregiver may become primary. Only the primary's score goes on the PAAF and drives the tier. |
| 3 | Caregiver and legal representative | Separate RelatedPerson records with separate relationship codes, and one Consent per person for their own data. |
| 4 | Caregiver on Medicare | The caregiver's MBI is a RelatedPerson identifier, and their own Patient record links to it with Patient.link. |
| 5 | Time and history | Every assessment is a dated Encounter; each accepted tier assignment gets its own tier Observation; EpisodeOfCare holds the alignment period. Reassessments are accepted every 180 days for stage or caregiver changes and every 30 days for residence changes. |
| 6 | Tier edge cases | Covered by the [synthetic personas](personas.html), including the RCC tier (p09, p18), a memory care move (p19), and a revised diagnosis (p13). |
| 7 | Canonical URL and local codes | https://annmiddleton.github.io/guide-dementia-fhir-demo, with local code systems for concepts that have no standard code. |
| 8 | Licensed instruments | Scores and item numbers only for ZBI-22, CDR, FAST, and MoCA; no question text. |
| 9 | Versions | FHIR R4 (4.0.1) and US Core 6.1.0, which implements USCDI v3. |
| 10 | Questions the data must answer | Tier counts, respite eligibility, ZBI change, PROMIS-10 maintain or improve rate, and share of patients with multiple caregivers. |
| 11 | Proportions for a larger data set | 32% high caregiver strain and about half of patients with multiple caregivers. |
| 12 | Caregiver assessment | An original questionnaire built on RFA Appendix B Section 1.2 domains, with items informed by published work, kept separate from the ZBI-22. |
| 13 | Mapping strategy | Standard codes first; local codes only for gaps and treated as temporary; ConceptMaps from PAAF values and an example EHR flowsheet, plus an illustrative PAAF Questionnaire ([Mappings](mappings.html)); align to CMS's PAAF Questionnaire and value sets once public. |
| 14 | Independence | Package ID annmiddleton.guide.dementia.demo, title marked Unofficial Demonstration, and a disclaimer on the home page. |
