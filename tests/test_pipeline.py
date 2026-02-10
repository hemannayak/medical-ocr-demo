
import os
import sys

# Ensure project root is in path
sys.path.append(os.getcwd())

from nlp import lab_report_parser, prescription_parser
from fhir import observation_fhir, medication_fhir
from utils.medical_mappings import get_loinc_code, get_snomed_code

def test_pipeline():
    print("--- Testing Medical Mappings ---")
    print(f"Hemoglobin -> {get_loinc_code('Hemoglobin')}")
    print(f"Paracetamol -> {get_snomed_code('Paracetamol')}")
    
    print("\n--- Testing Lab Report Flow ---")
    mock_lab_text = """
    Patient Name: John Doe
    Age: 30 Years
    Sex: Male
    
    Test Name       Result      Unit      Ref Range
    Hemoglobin      13.5        g/dL      13-17
    WBC Count       8000        /cumm     4000-11000
    Random Noise    123         xyz
    """
    
    parsed = lab_report_parser.parse_lab_report(mock_lab_text)
    print(f"Parsed {len(parsed['results'])} results.")
    
    # Check enrichment
    for item in parsed['results']:
        code = get_loinc_code(item['test_name'])
        print(f"  - {item['test_name']} ({item['value']} {item['unit']}) -> LOINC: {code['code']}")
        
    # Check FHIR
    fhir_bundle = observation_fhir.build_observation(parsed['results'], parsed['patient_info'])
    print(f"\nFHIR Bundle Generated (Length: {len(fhir_bundle)} chars)")
    if "718-7" in fhir_bundle:
        print("✅ SUCCESS: LOINC Code 718-7 found in FHIR Bundle.")
    else:
        print("❌ FAILURE: LOINC Code not found.")

    print("\n--- Testing Prescription Flow ---")
    mock_rx_text = """
    Dr. Smith MBBS
    Patient: Jane Doe
    Rx
    Paracetamol 500mg BID 5 days
    Amoxicillin 250mg TID 3 days
    """
    
    parsed_rx = prescription_parser.parse_prescription(mock_rx_text)
    print(f"Parsed {len(parsed_rx['results'])} meds.")
    
    fhir_rx = medication_fhir.build_medication_request(parsed_rx['results'], parsed_rx['patient_info'])
    if "387517004" in fhir_rx: # Paracetamol
        print("✅ SUCCESS: SNOMED Code 387517004 found in FHIR Bundle.")
    else:
        print("❌ FAILURE: SNOMED Code not found.")

if __name__ == "__main__":
    test_pipeline()
