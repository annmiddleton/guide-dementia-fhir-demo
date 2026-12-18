// Written by conceptmaps.py. Edit the script, not this file.

CodeSystem: PAAFValuesIllustrative
Id: paaf-values-illustrative
Title: "PAAF Flat-File Values (Illustrative)"
Description: "Illustrative PAAF field values, coded as field.value. CMS publishes the real PAAF template only to GUIDE participants; replace these with its values."
* ^experimental = true
* ^caseSensitive = true
* ^content = #complete
* #has_pcg.1 "Caregiver status: Yes, one caregiver"
* #has_pcg.2 "Caregiver status: Yes, multiple caregivers"
* #has_pcg.0 "Caregiver status: No"
* #has_pcg.9 "Caregiver status: Undetermined"
* #residence_type.1 "Residence type: Private residence"
* #residence_type.2 "Residence type: Residential care community (approved RCC partner)"
* #residence_type.3 "Residence type: Memory care unit"
* #residence_type.4 "Residence type: Long-term nursing home"
* #residence_type.8 "Residence type: Other"
* #assessment_type.1 "Assessment type: Initial assessment"
* #assessment_type.2 "Assessment type: Reassessment"
* #assessment_type.3 "Assessment type: Unalignment"
* #reassessment_reason.1 "Reassessment reason: Change in dementia stage"
* #reassessment_reason.2 "Reassessment reason: Change in caregiver burden"
* #reassessment_reason.3 "Reassessment reason: Change in caregiver"
* #reassessment_reason.4 "Reassessment reason: Change in residence type"
* #unalignment_reason.1 "Unalignment reason: Patient died"
* #unalignment_reason.2 "Unalignment reason: Enrolled in hospice"
* #unalignment_reason.3 "Unalignment reason: Long-term nursing home"
* #unalignment_reason.4 "Unalignment reason: Enrolled in Medicare Advantage or PACE"
* #unalignment_reason.5 "Unalignment reason: Patient or caregiver request"
* #unalignment_reason.6 "Unalignment reason: Ineligible residence"
* #unalignment_reason.7 "Unalignment reason: Moved out of service area"
* #unalignment_reason.8 "Unalignment reason: No longer has dementia"
* #unalignment_reason.9 "Unalignment reason: CDR under 1 or FAST under 4 (from one vendor's field list)"
* #staging_tool.1 "Staging instrument: CDR"
* #staging_tool.2 "Staging instrument: FAST"
* #pcg_relationship.1 "Caregiver relationship: Spouse or partner"
* #pcg_relationship.2 "Caregiver relationship: Adult child"
* #pcg_relationship.3 "Caregiver relationship: Other relative"
* #pcg_relationship.4 "Caregiver relationship: Friend"
* #pcg_relationship.5 "Caregiver relationship: Neighbor"

CodeSystem: EHRFlowsheetExample
Id: ehr-flowsheet-example
Title: "Example EHR Flowsheet Values"
Description: "Invented EHR flowsheet rows and values, coded as row.value, used to show translation into the GUIDE model."
* ^experimental = true
* ^caseSensitive = true
* ^content = #complete
* #FS-210.SPOUSE "Primary support person: Spouse"
* #FS-210.ADULT-CHILD "Primary support person: Adult child"
* #FS-210.PAID-AIDE "Primary support person: Paid home aide"
* #FS-210.NONE "Primary support person: None"
* #FS-210.UNKNOWN "Primary support person: Unknown"
* #FS-220.HOME "Lives in: Home"
* #FS-220.HOME-FAMILY "Lives in: Home with family"
* #FS-220.ALF "Lives in: Assisted living facility"
* #FS-220.MCU "Lives in: Memory care unit"
* #FS-220.SNF-LTC "Lives in: Skilled nursing, long-term"
* #FS-220.SNF-REHAB "Lives in: Skilled nursing, short-term rehab"
* #FS-230.1 "FAST stage: FAST 1"
* #FS-230.2 "FAST stage: FAST 2"
* #FS-230.3 "FAST stage: FAST 3"
* #FS-230.4 "FAST stage: FAST 4"
* #FS-230.5 "FAST stage: FAST 5"
* #FS-230.6a "FAST stage: FAST 6a"
* #FS-230.6b "FAST stage: FAST 6b"
* #FS-230.6c "FAST stage: FAST 6c"
* #FS-230.6d "FAST stage: FAST 6d"
* #FS-230.6e "FAST stage: FAST 6e"
* #FS-230.7a "FAST stage: FAST 7a"
* #FS-230.7b "FAST stage: FAST 7b"
* #FS-230.7c "FAST stage: FAST 7c"
* #FS-230.7d "FAST stage: FAST 7d"
* #FS-230.7e "FAST stage: FAST 7e"
* #FS-230.7f "FAST stage: FAST 7f"
* #FS-230.6 "FAST stage: FAST 6 (no substage)"

Instance: paaf-to-guide
InstanceOf: ConceptMap
Usage: #definition
* url = "https://annmiddleton.github.io/guide-dementia-fhir-demo/ConceptMap/paaf-to-guide"
* name = "PaafToGuide"
* title = "PAAF to GUIDE"
* status = #draft
* experimental = true
* description = "Maps illustrative PAAF flat-file values to the GUIDE model's codes, using HL7 RoleCode for caregiver relationship."
* group[0].source = "https://annmiddleton.github.io/guide-dementia-fhir-demo/CodeSystem/paaf-values-illustrative"
* group[0].target = "https://annmiddleton.github.io/guide-dementia-fhir-demo/CodeSystem/guide-local"
* group[0].element[0].code = #has_pcg.1
* group[0].element[0].display = "Caregiver status: Yes, one caregiver"
* group[0].element[0].target[0].code = #pcg-yes-one
* group[0].element[0].target[0].equivalence = #equivalent
* group[0].element[1].code = #has_pcg.2
* group[0].element[1].display = "Caregiver status: Yes, multiple caregivers"
* group[0].element[1].target[0].code = #pcg-yes-multiple
* group[0].element[1].target[0].equivalence = #equivalent
* group[0].element[2].code = #has_pcg.0
* group[0].element[2].display = "Caregiver status: No"
* group[0].element[2].target[0].code = #pcg-no
* group[0].element[2].target[0].equivalence = #equivalent
* group[0].element[3].code = #has_pcg.9
* group[0].element[3].display = "Caregiver status: Undetermined"
* group[0].element[3].target[0].code = #pcg-undetermined
* group[0].element[3].target[0].equivalence = #equivalent
* group[0].element[3].target[0].comment = "Tier stays pending until resolved."
* group[0].element[4].code = #residence_type.1
* group[0].element[4].display = "Residence type: Private residence"
* group[0].element[4].target[0].code = #res-private
* group[0].element[4].target[0].equivalence = #equivalent
* group[0].element[5].code = #residence_type.2
* group[0].element[5].display = "Residence type: Residential care community (approved RCC partner)"
* group[0].element[5].target[0].code = #res-rcc
* group[0].element[5].target[0].equivalence = #equivalent
* group[0].element[5].target[0].comment = "RCC tier, any stage; no GUIDE respite (PMP v3.0)."
* group[0].element[6].code = #residence_type.3
* group[0].element[6].display = "Residence type: Memory care unit"
* group[0].element[6].target[0].code = #res-memory-care
* group[0].element[6].target[0].equivalence = #equivalent
* group[0].element[6].target[0].comment = "Ineligible residence: 15-day transition, then unalignment."
* group[0].element[7].code = #residence_type.4
* group[0].element[7].display = "Residence type: Long-term nursing home"
* group[0].element[7].target[0].code = #res-nursing-home
* group[0].element[7].target[0].equivalence = #equivalent
* group[0].element[7].target[0].comment = "Stay of 101 days or more. Not eligible; triggers unalignment."
* group[0].element[8].code = #residence_type.8
* group[0].element[8].display = "Residence type: Other"
* group[0].element[8].target[0].equivalence = #unmatched
* group[0].element[8].target[0].comment = "No GUIDE category. Follow up before tiering."
* group[0].element[9].code = #assessment_type.1
* group[0].element[9].display = "Assessment type: Initial assessment"
* group[0].element[9].target[0].code = #assess-initial
* group[0].element[9].target[0].equivalence = #equivalent
* group[0].element[10].code = #assessment_type.2
* group[0].element[10].display = "Assessment type: Reassessment"
* group[0].element[10].target[0].code = #assess-reassessment
* group[0].element[10].target[0].equivalence = #equivalent
* group[0].element[11].code = #assessment_type.3
* group[0].element[11].display = "Assessment type: Unalignment"
* group[0].element[11].target[0].code = #assess-unalignment
* group[0].element[11].target[0].equivalence = #equivalent
* group[0].element[12].code = #reassessment_reason.1
* group[0].element[12].display = "Reassessment reason: Change in dementia stage"
* group[0].element[12].target[0].code = #reason-stage-change
* group[0].element[12].target[0].equivalence = #equivalent
* group[0].element[13].code = #reassessment_reason.2
* group[0].element[13].display = "Reassessment reason: Change in caregiver burden"
* group[0].element[13].target[0].code = #reason-caregiver-burden
* group[0].element[13].target[0].equivalence = #equivalent
* group[0].element[14].code = #reassessment_reason.3
* group[0].element[14].display = "Reassessment reason: Change in caregiver"
* group[0].element[14].target[0].code = #reason-new-caregiver
* group[0].element[14].target[0].equivalence = #narrower
* group[0].element[14].target[0].comment = "Source covers loss or replacement; target is a new primary caregiver only. If no caregiver remains, use reason-caregiver-loss."
* group[0].element[15].code = #reassessment_reason.4
* group[0].element[15].display = "Reassessment reason: Change in residence type"
* group[0].element[15].target[0].code = #reason-residence-change
* group[0].element[15].target[0].equivalence = #equivalent
* group[0].element[15].target[0].comment = "Accepted every 30 days; stage and caregiver changes every 180 days."
* group[0].element[16].code = #unalignment_reason.1
* group[0].element[16].display = "Unalignment reason: Patient died"
* group[0].element[16].target[0].code = #unalign-death
* group[0].element[16].target[0].equivalence = #equivalent
* group[0].element[17].code = #unalignment_reason.2
* group[0].element[17].display = "Unalignment reason: Enrolled in hospice"
* group[0].element[17].target[0].code = #unalign-hospice
* group[0].element[17].target[0].equivalence = #equivalent
* group[0].element[18].code = #unalignment_reason.3
* group[0].element[18].display = "Unalignment reason: Long-term nursing home"
* group[0].element[18].target[0].code = #unalign-nursing-home
* group[0].element[18].target[0].equivalence = #equivalent
* group[0].element[19].code = #unalignment_reason.4
* group[0].element[19].display = "Unalignment reason: Enrolled in Medicare Advantage or PACE"
* group[0].element[19].target[0].code = #unalign-ma-pace
* group[0].element[19].target[0].equivalence = #equivalent
* group[0].element[20].code = #unalignment_reason.5
* group[0].element[20].display = "Unalignment reason: Patient or caregiver request"
* group[0].element[20].target[0].code = #unalign-request
* group[0].element[20].target[0].equivalence = #equivalent
* group[0].element[20].target[0].comment = "Includes choosing a different GUIDE participant."
* group[0].element[21].code = #unalignment_reason.6
* group[0].element[21].display = "Unalignment reason: Ineligible residence"
* group[0].element[21].target[0].code = #unalign-ineligible-residence
* group[0].element[21].target[0].equivalence = #equivalent
* group[0].element[21].target[0].comment = "Memory care unit, or an RCC without an approved partner arrangement."
* group[0].element[22].code = #unalignment_reason.7
* group[0].element[22].display = "Unalignment reason: Moved out of service area"
* group[0].element[22].target[0].code = #unalign-moved-out
* group[0].element[22].target[0].equivalence = #equivalent
* group[0].element[23].code = #unalignment_reason.8
* group[0].element[23].display = "Unalignment reason: No longer has dementia"
* group[0].element[23].target[0].code = #unalign-no-dementia
* group[0].element[23].target[0].equivalence = #equivalent
* group[0].element[23].target[0].comment = "Requires a clinician's written attestation (persona p13)."
* group[0].element[24].code = #unalignment_reason.9
* group[0].element[24].display = "Unalignment reason: CDR under 1 or FAST under 4 (from one vendor's field list)"
* group[0].element[24].target[0].code = #unalign-no-dementia
* group[0].element[24].target[0].equivalence = #inexact
* group[0].element[24].target[0].comment = "CMS v3.0 unaligns on a clinician's attestation, not a score. CDR 0.5 and FAST 1 to 3 still fall in the low complexity tier."
* group[0].element[25].code = #staging_tool.1
* group[0].element[25].display = "Staging instrument: CDR"
* group[0].element[25].target[0].code = #cdr-global
* group[0].element[25].target[0].equivalence = #equivalent
* group[0].element[25].target[0].comment = "Score carried as a number in valueQuantity."
* group[0].element[26].code = #staging_tool.2
* group[0].element[26].display = "Staging instrument: FAST"
* group[0].element[26].target[0].code = #fast-stage
* group[0].element[26].target[0].equivalence = #equivalent
* group[0].element[26].target[0].comment = "Stage carried as a code in valueCodeableConcept."
* group[1].source = "https://annmiddleton.github.io/guide-dementia-fhir-demo/CodeSystem/paaf-values-illustrative"
* group[1].target = "http://terminology.hl7.org/CodeSystem/v3-RoleCode"
* group[1].element[0].code = #pcg_relationship.1
* group[1].element[0].display = "Caregiver relationship: Spouse or partner"
* group[1].element[0].target[0].code = #SPS
* group[1].element[0].target[0].equivalence = #narrower
* group[1].element[0].target[0].comment = "SPS is spouse; a partner who is not a spouse maps less exactly."
* group[1].element[1].code = #pcg_relationship.2
* group[1].element[1].display = "Caregiver relationship: Adult child"
* group[1].element[1].target[0].code = #CHILD
* group[1].element[1].target[0].equivalence = #equivalent
* group[1].element[2].code = #pcg_relationship.3
* group[1].element[2].display = "Caregiver relationship: Other relative"
* group[1].element[2].target[0].code = #FAMMEMB
* group[1].element[2].target[0].equivalence = #equivalent
* group[1].element[3].code = #pcg_relationship.4
* group[1].element[3].display = "Caregiver relationship: Friend"
* group[1].element[3].target[0].code = #FRND
* group[1].element[3].target[0].equivalence = #equivalent
* group[1].element[4].code = #pcg_relationship.5
* group[1].element[4].display = "Caregiver relationship: Neighbor"
* group[1].element[4].target[0].code = #NBOR
* group[1].element[4].target[0].equivalence = #equivalent

Instance: ehr-flowsheet-to-guide
InstanceOf: ConceptMap
Usage: #definition
* url = "https://annmiddleton.github.io/guide-dementia-fhir-demo/ConceptMap/ehr-flowsheet-to-guide"
* name = "EhrFlowsheetToGuide"
* title = "EHR Flowsheet to GUIDE"
* status = #draft
* experimental = true
* description = "Maps an invented EHR flowsheet to the GUIDE model's codes, including values that cannot be mapped without follow-up."
* group[0].source = "https://annmiddleton.github.io/guide-dementia-fhir-demo/CodeSystem/ehr-flowsheet-example"
* group[0].target = "https://annmiddleton.github.io/guide-dementia-fhir-demo/CodeSystem/guide-local"
* group[0].element[0].code = #FS-210.SPOUSE
* group[0].element[0].display = "Primary support person: Spouse"
* group[0].element[0].target[0].code = #pcg-yes-one
* group[0].element[0].target[0].equivalence = #inexact
* group[0].element[0].target[0].comment = "Confirms a caregiver exists; count all caregivers before choosing one or multiple."
* group[0].element[1].code = #FS-210.ADULT-CHILD
* group[0].element[1].display = "Primary support person: Adult child"
* group[0].element[1].target[0].code = #pcg-yes-one
* group[0].element[1].target[0].equivalence = #inexact
* group[0].element[1].target[0].comment = "Same as above."
* group[0].element[2].code = #FS-210.PAID-AIDE
* group[0].element[2].display = "Primary support person: Paid home aide"
* group[0].element[2].target[0].equivalence = #unmatched
* group[0].element[2].target[0].comment = "GUIDE caregivers are unpaid, so a paid aide is not a caregiver. Ask about unpaid help."
* group[0].element[3].code = #FS-210.NONE
* group[0].element[3].display = "Primary support person: None"
* group[0].element[3].target[0].code = #pcg-no
* group[0].element[3].target[0].equivalence = #equivalent
* group[0].element[4].code = #FS-210.UNKNOWN
* group[0].element[4].display = "Primary support person: Unknown"
* group[0].element[4].target[0].code = #pcg-undetermined
* group[0].element[4].target[0].equivalence = #equivalent
* group[0].element[5].code = #FS-220.HOME
* group[0].element[5].display = "Lives in: Home"
* group[0].element[5].target[0].code = #res-private
* group[0].element[5].target[0].equivalence = #equivalent
* group[0].element[6].code = #FS-220.HOME-FAMILY
* group[0].element[6].display = "Lives in: Home with family"
* group[0].element[6].target[0].code = #res-private
* group[0].element[6].target[0].equivalence = #wider
* group[0].element[6].target[0].comment = "Private residence also covers living alone."
* group[0].element[7].code = #FS-220.ALF
* group[0].element[7].display = "Lives in: Assisted living facility"
* group[0].element[7].target[0].code = #res-rcc
* group[0].element[7].target[0].equivalence = #narrower
* group[0].element[7].target[0].comment = "Only if the facility is an approved RCC partner. Otherwise a 60-day transition, then unalignment."
* group[0].element[8].code = #FS-220.MCU
* group[0].element[8].display = "Lives in: Memory care unit"
* group[0].element[8].target[0].code = #res-memory-care
* group[0].element[8].target[0].equivalence = #equivalent
* group[0].element[8].target[0].comment = "Ineligible residence: 15-day transition, then unalignment."
* group[0].element[9].code = #FS-220.SNF-LTC
* group[0].element[9].display = "Lives in: Skilled nursing, long-term"
* group[0].element[9].target[0].code = #res-nursing-home
* group[0].element[9].target[0].equivalence = #equivalent
* group[0].element[10].code = #FS-220.SNF-REHAB
* group[0].element[10].display = "Lives in: Skilled nursing, short-term rehab"
* group[0].element[10].target[0].equivalence = #unmatched
* group[0].element[10].target[0].comment = "A short stay is not the usual residence. Record where the patient will live after discharge."
* group[0].element[11].code = #FS-230.1
* group[0].element[11].display = "FAST stage: FAST 1"
* group[0].element[11].target[0].code = #fast-1
* group[0].element[11].target[0].equivalence = #equivalent
* group[0].element[12].code = #FS-230.2
* group[0].element[12].display = "FAST stage: FAST 2"
* group[0].element[12].target[0].code = #fast-2
* group[0].element[12].target[0].equivalence = #equivalent
* group[0].element[13].code = #FS-230.3
* group[0].element[13].display = "FAST stage: FAST 3"
* group[0].element[13].target[0].code = #fast-3
* group[0].element[13].target[0].equivalence = #equivalent
* group[0].element[14].code = #FS-230.4
* group[0].element[14].display = "FAST stage: FAST 4"
* group[0].element[14].target[0].code = #fast-4
* group[0].element[14].target[0].equivalence = #equivalent
* group[0].element[15].code = #FS-230.5
* group[0].element[15].display = "FAST stage: FAST 5"
* group[0].element[15].target[0].code = #fast-5
* group[0].element[15].target[0].equivalence = #equivalent
* group[0].element[16].code = #FS-230.6a
* group[0].element[16].display = "FAST stage: FAST 6a"
* group[0].element[16].target[0].code = #fast-6a
* group[0].element[16].target[0].equivalence = #equivalent
* group[0].element[17].code = #FS-230.6b
* group[0].element[17].display = "FAST stage: FAST 6b"
* group[0].element[17].target[0].code = #fast-6b
* group[0].element[17].target[0].equivalence = #equivalent
* group[0].element[18].code = #FS-230.6c
* group[0].element[18].display = "FAST stage: FAST 6c"
* group[0].element[18].target[0].code = #fast-6c
* group[0].element[18].target[0].equivalence = #equivalent
* group[0].element[19].code = #FS-230.6d
* group[0].element[19].display = "FAST stage: FAST 6d"
* group[0].element[19].target[0].code = #fast-6d
* group[0].element[19].target[0].equivalence = #equivalent
* group[0].element[20].code = #FS-230.6e
* group[0].element[20].display = "FAST stage: FAST 6e"
* group[0].element[20].target[0].code = #fast-6e
* group[0].element[20].target[0].equivalence = #equivalent
* group[0].element[21].code = #FS-230.7a
* group[0].element[21].display = "FAST stage: FAST 7a"
* group[0].element[21].target[0].code = #fast-7a
* group[0].element[21].target[0].equivalence = #equivalent
* group[0].element[22].code = #FS-230.7b
* group[0].element[22].display = "FAST stage: FAST 7b"
* group[0].element[22].target[0].code = #fast-7b
* group[0].element[22].target[0].equivalence = #equivalent
* group[0].element[23].code = #FS-230.7c
* group[0].element[23].display = "FAST stage: FAST 7c"
* group[0].element[23].target[0].code = #fast-7c
* group[0].element[23].target[0].equivalence = #equivalent
* group[0].element[24].code = #FS-230.7d
* group[0].element[24].display = "FAST stage: FAST 7d"
* group[0].element[24].target[0].code = #fast-7d
* group[0].element[24].target[0].equivalence = #equivalent
* group[0].element[25].code = #FS-230.7e
* group[0].element[25].display = "FAST stage: FAST 7e"
* group[0].element[25].target[0].code = #fast-7e
* group[0].element[25].target[0].equivalence = #equivalent
* group[0].element[26].code = #FS-230.7f
* group[0].element[26].display = "FAST stage: FAST 7f"
* group[0].element[26].target[0].code = #fast-7f
* group[0].element[26].target[0].equivalence = #equivalent
* group[0].element[27].code = #FS-230.6
* group[0].element[27].display = "FAST stage: FAST 6 (no substage)"
* group[0].element[27].target[0].code = #fast-6a
* group[0].element[27].target[0].equivalence = #narrower
* group[0].element[27].target[0].comment = "Substage missing. Stage 6 is enough for the tier (moderate or severe), but ask for the substage."
