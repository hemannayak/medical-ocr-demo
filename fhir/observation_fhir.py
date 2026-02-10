
import json
import datetime
import uuid
from utils.medical_mappings import get_loinc_code, get_ucum_unit

def build_observation(structured_data_list, patient_info=None):
    """
    Converts list of lab report entries into FHIR R4 Observation Bundle.
    """
    fhir_resources = []
    
    # 1. Create Patient Resource
    patient_id = str(uuid.uuid4())
    patient_resource = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [
            {
                "use": "official",
                "text": patient_info.get('name', 'Unknown')
            }
        ],
        "gender": patient_info.get('sex', 'unknown').lower()
    }
    
    # Age extension
    if patient_info.get('age') and 'N/A' not in patient_info['age']:
         patient_resource["extension"] = [{
             "url": "http://hl7.org/fhir/StructureDefinition/patient-age",
             "valueString": patient_info['age']
         }]
         
    fhir_resources.append(patient_resource)

    # 2. Create Observations
    for data in structured_data_list:
        resource_id = str(uuid.uuid4())
        effective_datetime = datetime.datetime.now().isoformat()
        
        test_name = data.get('test_name', 'Unknown')
        value = data.get('value', '')
        unit = data.get('unit', '')
        ref_range = data.get('reference_range', '')
        flag = data.get('flag', 'Normal')
        
        # Get Standard Codes
        loinc = get_loinc_code(test_name)
        ucum_unit = get_ucum_unit(unit)
        
        # Parse value to float if possible for valueQuantity
        try:
            val_float = float(value)
        except:
            val_float = None

        resource = {
            "resourceType": "Observation",
            "id": resource_id,
            "status": "final",
            "category": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                            "code": "laboratory",
                            "display": "Laboratory"
                        }
                    ]
                }
            ],
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": loinc['code'],
                        "display": loinc['display']
                    }
                ],
                "text": test_name
            },
            "subject": {
                "reference": f"Patient/{patient_id}",
                "display": patient_info.get('name', 'Unknown')
            },
            "effectiveDateTime": effective_datetime,
            "interpretation": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation",
                            "code": "H" if flag == "High" else ("L" if flag == "Low" else "N"),
                            "display": flag
                        }
                    ],
                    "text": flag
                }
            ]
        }
        
        # Add Value
        if val_float is not None:
            resource["valueQuantity"] = {
                "value": val_float,
                "unit": unit,
                "system": "http://unitsofmeasure.org",
                "code": ucum_unit
            }
        else:
             resource["valueString"] = value
             
        # Add Reference Range
        if ref_range and ref_range != "Unknown":
            # Try to parse low/high
            low = None
            high = None
            try:
                if '-' in ref_range:
                    parts = ref_range.split('-')
                    low = float(parts[0].strip())
                    high = float(parts[1].strip())
            except:
                pass
                
            range_obj = {"text": ref_range}
            if low is not None:
                range_obj["low"] = {"value": low, "unit": unit}
            if high is not None:
                range_obj["high"] = {"value": high, "unit": unit}
                
            resource["referenceRange"] = [range_obj]
        
        # Add Confidence as Extension
        if 'confidence' in data:
             resource["extension"] = [
                {
                    "url": "http://example.org/fhir/StructureDefinition/confidence-score",
                    "valueDecimal": data['confidence']
                }
            ]

        fhir_resources.append(resource)
        
    # Wrap in Bundle
    bundle = {
        "resourceType": "Bundle",
        "id": str(uuid.uuid4()),
        "type": "collection",
        "entry": [{"resource": r} for r in fhir_resources]
    }
        
    return json.dumps(bundle, indent=2)
