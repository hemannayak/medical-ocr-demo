import json
import datetime
import uuid

def build_observation(lab_results_list, patient_info=None):
    """
    Converts list of lab result entries into FHIR R4 Observation resources.
    """
    fhir_resources = []
    
    # Create Patient Resource if info is present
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
        fhir_resources.append(patient_resource)
    
    for result in lab_results_list:
        resource_id = str(uuid.uuid4())
        effective_datetime = datetime.datetime.now().isoformat()
        
        test_name = result.get('test_name', 'Unknown')
        value = result.get('value', '')
        unit = result.get('unit', '')
        ref_range = result.get('reference_range', '')
        flag = result.get('flag', 'Normal')
        
        # Determine value type (Quantity or String)
        try:
            val_float = float(value)
            value_element = {
                "valueQuantity": {
                    "value": val_float,
                    "unit": unit,
                    "system": "http://unitsofmeasure.org",
                    "code": unit
                }
            }
        except:
             value_element = {
                "valueString": f"{value} {unit}"
            }
        
        resource = {
            "resourceType": "Observation",
            "id": resource_id,
            "status": "final",
            "code": {
                "text": test_name,
                "coding": [
                     {
                        "system": "http://loinc.org",
                        "code": "Unknown",
                        "display": test_name
                    }
                ]
            },
            # Link to Patient
            "subject": {
                "reference": f"Patient/{patient_resource['id']}" if patient_info else "Patient/Unknown"
            },
            "effectiveDateTime": effective_datetime,
            "interpretation": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation",
                            "code": "N" if flag == "Normal" else ("H" if flag == "High" else "L"),
                            "display": flag
                        }
                    ]
                }
            ],
            "referenceRange": [
                {
                    "text": ref_range
                }
            ],
             "extension": [
                {
                    "url": "http://example.org/fhir/StructureDefinition/confidence-score",
                    "valueDecimal": result.get('confidence', 0.5)
                }
            ]
        }
        
        # Merge value element
        resource.update(value_element)
        fhir_resources.append(resource)
        
    return json.dumps(fhir_resources, indent=2)
