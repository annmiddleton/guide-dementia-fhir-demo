// ---------------------------------------------------------------- people

Profile: GUIDEPatient
Parent: $USCorePatient
Id: guide-patient
Title: "GUIDE Patient"
Description: "A person living with dementia who is, or is being assessed for, alignment to a GUIDE participant. Adds the Medicare Beneficiary Identifier (MBI)."
* ^experimental = true
* identifier ^slicing.discriminator.type = #value
* identifier ^slicing.discriminator.path = "system"
* identifier ^slicing.rules = #open
* identifier contains mbi 0..1 MS
* identifier[mbi].system = $MBI (exactly)
* identifier[mbi].value 1..1

Profile: GUIDECaregiver
Parent: $USCoreRelatedPerson
Id: guide-caregiver
Title: "GUIDE Caregiver"
Description: "An unpaid caregiver as GUIDE defines one: a relative or unpaid nonrelative who helps with activities of daily living or instrumental activities of daily living. A legal representative who is not a caregiver uses US Core RelatedPerson instead (Build decision 3). A caregiver on Medicare carries an MBI and links to their own Patient record (Build decision 4)."
* ^experimental = true
* extension contains
    PrimaryCaregiver named primaryCaregiver 1..1 MS and
    LivesWithPatient named livesWithPatient 0..1 MS
* relationship 1..* MS
* identifier ^slicing.discriminator.type = #value
* identifier ^slicing.discriminator.path = "system"
* identifier ^slicing.rules = #open
* identifier contains mbi 0..1 MS
* identifier[mbi].system = $MBI (exactly)
* identifier[mbi].value 1..1
* obeys guide-caregiver-role

Invariant: guide-caregiver-role
Description: "A GUIDE caregiver carries the local caregiver relationship code."
Expression: "relationship.coding.where(system = 'https://annmiddleton.github.io/guide-dementia-fhir-demo/CodeSystem/guide-local' and code = 'caregiver').exists()"
Severity: #error

// ---------------------------------------------------------------- assessments

Profile: GUIDEAssessmentEncounter
Parent: $USCoreEncounter
Id: guide-assessment-encounter
Title: "GUIDE Assessment Encounter"
Description: "One dated GUIDE assessment: initial, reassessment, annual, or unalignment (Build decision 5). Every assessment Observation and QuestionnaireResponse points to its Encounter."
* ^experimental = true
* type 1..* MS
* episodeOfCare 1..1 MS
* episodeOfCare only Reference(GUIDEAlignment)
* reasonCode MS
* reasonCode from GUIDEAssessmentReasonVS (extensible)
* period.start 1..1 MS
* obeys guide-assessment-type

Invariant: guide-assessment-type
Description: "The Encounter type includes a GUIDE assessment type."
Expression: "type.coding.where(system = 'https://annmiddleton.github.io/guide-dementia-fhir-demo/CodeSystem/guide-local' and code.startsWith('assess-')).exists()"
Severity: #error

Profile: GUIDEAlignment
Parent: EpisodeOfCare
Id: guide-alignment
Title: "GUIDE Alignment"
Description: "The period a patient is aligned to a GUIDE participant. A finished alignment records its end date and unalignment reason."
* ^experimental = true
* extension contains UnalignmentReason named unalignmentReason 0..1 MS
* patient only Reference(GUIDEPatient)
* managingOrganization 1..1 MS
* managingOrganization only Reference($USCoreOrganization)
* period 1..1 MS
* period.start 1..1 MS
* careManager MS
* team MS
* obeys guide-unalignment

Invariant: guide-unalignment
Description: "A finished alignment has an end date and an unalignment reason."
Expression: "status = 'finished' implies (period.end.exists() and extension('https://annmiddleton.github.io/guide-dementia-fhir-demo/StructureDefinition/unalignment-reason').exists())"
Severity: #error

// ---------------------------------------------------------------- observations

Profile: GUIDEDementiaStaging
Parent: $USCoreScreeningAssessment
Id: guide-dementia-staging
Title: "GUIDE Dementia Staging"
Description: "Dementia stage from one of the CMS-approved tools: Clinical Dementia Rating (CDR) global score or Functional Assessment Staging Tool (FAST) stage. Used for tiering (Payment Methodology Paper v3.0, Exhibit 5)."
* ^experimental = true
* code from GUIDEStagingInstrumentVS (required)
* value[x] 1..1 MS
* value[x] only Quantity or CodeableConcept
* encounter 1..1 MS
* encounter only Reference(GUIDEAssessmentEncounter)
* performer 1..* MS
* obeys guide-cdr-values and guide-fast-coded

Invariant: guide-cdr-values
Description: "A CDR global score is 0, 0.5, 1, 2, or 3."
Expression: "code.coding.where(code = 'cdr-global').exists() implies (value.ofType(Quantity).value in (0 | 0.5 | 1 | 2 | 3))"
Severity: #error

Invariant: guide-fast-coded
Description: "A FAST stage is a coded value from the GUIDE FAST stage codes (fast-1 to fast-7f)."
Expression: "code.coding.where(code = 'fast-stage').exists() implies value.ofType(CodeableConcept).coding.where(system = 'https://annmiddleton.github.io/guide-dementia-fhir-demo/CodeSystem/guide-local' and code.startsWith('fast-')).exists()"
Severity: #error

Profile: GUIDECaregiverBurden
Parent: $USCoreScreeningAssessment
Id: guide-caregiver-burden
Title: "GUIDE Caregiver Burden (ZBI-22 Total)"
Description: "A caregiver's Zarit Burden Interview 22-item total. The Observation is filed on the patient's record (subject) and points to the caregiver it describes (focus) and who answered (performer), because R4 does not allow a RelatedPerson as Observation.subject (Build decision 1). Every caregiver gets one, primary and secondary (Build decision 2)."
* ^experimental = true
* code = GUIDELocalCodes#zbi22-total
* value[x] 1..1 MS
* value[x] only integer
* focus 1..1 MS
* focus only Reference($USCoreRelatedPerson)
* performer 1..1 MS
* performer only Reference($USCoreRelatedPerson)
* encounter 1..1 MS
* encounter only Reference(GUIDEAssessmentEncounter)
* derivedFrom 1..1 MS
* derivedFrom only Reference(GUIDEZBIResponse)
* obeys guide-zbi-total-range

Invariant: guide-zbi-total-range
Description: "A ZBI-22 total is 0 to 88."
Expression: "value.ofType(integer) >= 0 and value.ofType(integer) <= 88"
Severity: #error

Profile: GUIDEPromisScore
Parent: $USCoreScreeningAssessment
Id: guide-promis-score
Title: "GUIDE PROMIS-10 T-Score"
Description: "PROMIS-10 Global Physical Health (LOINC 71971-6) or Global Mental Health T-score, used for the QoL-PLWD measure. Collected at initial and annual assessments, not at reassessments."
* ^experimental = true
* code from GUIDEPromisScoreVS (required)
* value[x] 1..1 MS
* value[x] only Quantity
* encounter 1..1 MS
* encounter only Reference(GUIDEAssessmentEncounter)
* derivedFrom 1..* MS

Profile: GUIDECaregiverStatus
Parent: $USCoreSimpleObservation
Id: guide-caregiver-status
Title: "GUIDE Caregiver Status"
Description: "Whether the patient has a caregiver (PAAF field has_pcg)."
* ^experimental = true
* code = GUIDELocalCodes#has-caregiver
* value[x] 1..1 MS
* value[x] only CodeableConcept
* valueCodeableConcept from GUIDECaregiverStatusVS (required)
* encounter 1..1 MS

Profile: GUIDEResidenceType
Parent: $USCoreSimpleObservation
Id: guide-residence-type
Title: "GUIDE Residence Type"
Description: "Where the patient lives (PAAF field residence_type). Residence feeds the tier, and patients in residential care communities are not eligible for GUIDE respite."
* ^experimental = true
* code = GUIDELocalCodes#residence-type
* value[x] 1..1 MS
* value[x] only CodeableConcept
* valueCodeableConcept from GUIDEResidenceTypeVS (required)
* encounter 1..1 MS

Profile: GUIDETier
Parent: Observation
Id: guide-tier
Title: "GUIDE Tier"
Description: "The GUIDE model tier from an accepted assessment, derived from dementia stage, caregiver status, residence, and the primary caregiver's ZBI-22 (Payment Methodology Paper v3.0, Exhibit 5). One per accepted assignment, so tier history is kept (Build decision 5). A reassessment that comes too soon (under 180 days for stage or caregiver changes, under 30 days for residence changes) produces no tier. The component records respite eligibility."
* ^experimental = true
* code = GUIDELocalCodes#guide-tier
* subject 1..1 MS
* subject only Reference(GUIDEPatient)
* effective[x] 1..1 MS
* effective[x] only dateTime
* value[x] 1..1 MS
* value[x] only CodeableConcept
* valueCodeableConcept from GUIDETierVS (required)
* encounter 1..1 MS
* encounter only Reference(GUIDEAssessmentEncounter)
* derivedFrom 3..* MS
* component 1..1 MS
* component.code = GUIDELocalCodes#respite-eligible
* component.value[x] 1..1
* component.value[x] only boolean

// ---------------------------------------------------------------- questionnaire responses

Profile: GUIDEZBIResponse
Parent: $USCoreQR
Id: guide-zbi-response
Title: "GUIDE ZBI-22 Response (Scores Only)"
Description: "A caregiver's 22 ZBI item scores (0 to 4 each). Item text is copyrighted (Mapi Research Trust) and is never stored (Build decision 8)."
* ^experimental = true
* questionnaire = "https://annmiddleton.github.io/guide-dementia-fhir-demo/Questionnaire/zbi-22"
* author 1..1 MS
* author only Reference($USCoreRelatedPerson)
* source MS
* item 22..22 MS
* item.text 0..0
* item.answer 1..1
* item.answer.value[x] only integer
* obeys guide-zbi-item-range

Invariant: guide-zbi-item-range
Description: "Each ZBI-22 item score is 0 to 4."
Expression: "item.answer.value.ofType(integer).all($this >= 0 and $this <= 4)"
Severity: #error

Profile: GUIDECaregiverAssessmentResponse
Parent: $USCoreQR
Id: guide-caregiver-assessment-response
Title: "GUIDE Caregiver Assessment Response"
Description: "Answers to the demonstration GUIDE Caregiver Assessment, which covers RFA Appendix B Section 1.2 domains (Build decision 12)."
* ^experimental = true
* questionnaire = "https://annmiddleton.github.io/guide-dementia-fhir-demo/Questionnaire/guide-caregiver-assessment"
* author 1..1 MS
* author only Reference($USCoreRelatedPerson)
