import json
import datetime
import uuid

def build_medication_request(structured_data_list):
    """
    Converts list of prescription entries into FHIR R4 MedicationRequest Bundle or list.
    """
    fhir_resources = []
    
    for data in structured_data_list:
        resource_id = str(uuid.uuid4())
        authored_on = datetime.datetime.now().isoformat()
        
        medicine = data.get('medicine', 'Unknown')
        strength = data.get('strength', '')
        frequency = data.get('frequency', '')
        duration = data.get('duration', '')
        
        medication_display = f"{medicine} {strength}".strip()
        
        resource = {
            "resourceType": "MedicationRequest",
            "id": resource_id,
            "status": "active",
            "intent": "order",
            "authoredOn": authored_on,
            "medicationCodeableConcept": {
                "text": medication_display,
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "Unknown", 
                        "display": medication_display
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
