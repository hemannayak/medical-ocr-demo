import json
import datetime
import uuid

from utils.medical_mappings import get_snomed_code

def build_medication_request(structured_data_list, patient_info=None):
    """
    Converts list of prescription entries into FHIR R4 MedicationRequest Bundle or list.
    """
    fhir_resources = []
    
    # 1. Create Patient Resource if info exists
    patient_resource = None
    if patient_info:
        patient_resource = {
            "resourceType": "Patient",
            "id": str(uuid.uuid4()),
            "name": [
                {
                    "use": "official",
                    "text": patient_info.get('name', 'Unknown')
                }
            ],
            "gender": patient_info.get('sex', 'unknown').lower(),
        }
        # Add age if available (heuristic birthDate not calculated to keep it simple, just storing extension or omitting)
        if patient_info.get('age') and patient_info['age'] != 'N/A':
             patient_resource["extension"] = [{
                 "url": "http://hl7.org/fhir/StructureDefinition/patient-age",
                 "valueInteger": int(patient_info['age'])
             }]
             
        fhir_resources.append(patient_resource)

    for data in structured_data_list:
        resource_id = str(uuid.uuid4())
        authored_on = datetime.datetime.now().isoformat()
        
        medicine = data.get('medicine', 'Unknown')
        strength = data.get('strength', '')
        frequency = data.get('frequency', '')
        duration = data.get('duration', '')
        
        medication_display = f"{medicine} {strength}".strip()
        
        # Get SNOMED Code
        snomed = get_snomed_code(medicine)
        
        resource = {
            "resourceType": "MedicationRequest",
            "id": resource_id,
            "status": "active",
            "intent": "order",
            "authoredOn": authored_on,
            # Link to Patient
            "subject": {
                "reference": f"Patient/{patient_resource['id']}" if patient_resource else "Patient/Unknown",
                "display": patient_info.get('name', 'Unknown') if patient_info else "Unknown"
            },
            "medicationCodeableConcept": {
                "text": medication_display,
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": snomed['code'], 
                        "display": snomed['display']
                    }
                ]
            },
            "dosageInstruction": [
                {
                    "text": f"{frequency} for {duration}",
                    "timing": {
                        "code": {
                            "text": frequency
                        }
                    },
                    "doseAndRate": [
                        {
                            "type": {
                                "coding": [
                                    {
                                        "system": "http://terminology.hl7.org/CodeSystem/dose-rate-type",
                                        "code": "ordered",
                                        "display": "Ordered"
                                    }
                                ]
                            },
                             # Extension for Confidence
                            "extension": [
                                {
                                    "url": "http://example.org/fhir/StructureDefinition/confidence-score",
                                    "valueDecimal": data.get('confidence', 0.5)
                                }
                            ]
                        }
                    ]
                }
            ]
        }
        fhir_resources.append(resource)
        
    return json.dumps(fhir_resources, indent=2)
