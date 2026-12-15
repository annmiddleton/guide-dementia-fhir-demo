Extension: PrimaryCaregiver
Id: primary-caregiver
Title: "Primary Caregiver"
Description: "Whether this person is the patient's primary caregiver. Only the primary caregiver's ZBI-22 score goes on the CMS Patient Assessment and Alignment Form and drives the GUIDE tier (Build decision 2)."
Context: RelatedPerson
* ^experimental = true
* value[x] only boolean
* valueBoolean 1..1

Extension: LivesWithPatient
Id: lives-with-patient
Title: "Lives With Patient"
Description: "Whether the caregiver lives with the patient (PAAF field pcg_residence)."
Context: RelatedPerson
* ^experimental = true
* value[x] only boolean
* valueBoolean 1..1

Extension: UnalignmentReason
Id: unalignment-reason
Title: "Unalignment Reason"
Description: "Why the patient's GUIDE alignment ended (PAAF field unalignment_reason)."
Context: EpisodeOfCare
* ^experimental = true
* value[x] only CodeableConcept
* valueCodeableConcept 1..1
* valueCodeableConcept from GUIDEUnalignmentReasonVS (extensible)
