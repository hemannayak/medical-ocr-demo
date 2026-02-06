import json
import datetime
import uuid

def build_fhir_json(structured_data):
    """
    Converts structured prescription data into FHIR R4 MedicationRequest JSON.
    
    Args:
        structured_data (dict): Dictionary with medicine, strength, frequency, duration.
        
    Returns:
        str: JSON string of the FHIR resource.
    """
    
    # Generate a random ID for the resource
    resource_id = str(uuid.uuid4())
    authored_on = datetime.datetime.now().isoformat()
    
    medicine = structured_data.get('medicine', 'Unknown')
    strength = structured_data.get('strength', '')
    frequency = structured_data.get('frequency', '')
    duration = structured_data.get('duration', '')
    
    # Construct the display string for the medication
    medication_display = f"{medicine} {strength}".strip()
    
    fhir_resource = {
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
                    "code": "Unknown", # In a real app, we would map to SNOMED CT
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
                        "doseQuantity": {
                            "value": 1, # Simplified assumption: 1 unit/tablet
                            "unit": "tablet", 
                            "system": "http://unitsofmeasure.org",
                            "code": "{tbl}"
                        }
                    }
                ]
            }
        ]
    }
    
    return json.dumps(fhir_resource, indent=2)
