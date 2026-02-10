
# Dictionary Mappings to emulate "AI" Entity Linking
# In a real production system, this would be a database lookup or API call (Ontoserver).

# Common Medicines -> SNOMED-CT (Product)
MEDICINE_MAPPINGS = {
    # Antibiotics
    "amoxicillin": {"code": "372665008", "display": "Amoxicillin (substance)"},
    "augmentin": {"code": "398093006", "display": "Amoxicillin + Clavulanic Acid"},
    "azithromycin": {"code": "387205007", "display": "Azithromycin (substance)"},
    "ciprofloxacin": {"code": "387544005", "display": "Ciprofloxacin (substance)"},
    
    # Pain / Fever
    "paracetamol": {"code": "387517004", "display": "Paracetamol (substance)"},
    "dolo": {"code": "387517004", "display": "Paracetamol (substance)"}, # Brand mapping
    "crocin": {"code": "387517004", "display": "Paracetamol (substance)"},
    "ibuprofen": {"code": "387207004", "display": "Ibuprofen (substance)"},
    "diclofenac": {"code": "397330009", "display": "Diclofenac (substance)"},
    
    # Chronic
    "metformin": {"code": "372567009", "display": "Metformin (substance)"},
    "atorvastatin": {"code": "386968000", "display": "Atorvastatin (substance)"},
    "amlodipine": {"code": "386864001", "display": "Amlodipine (substance)"},
    "telmisartan": {"code": "398512001", "display": "Telmisartan (substance)"},
    "pantoprazole": {"code": "387168006", "display": "Pantoprazole (substance)"},
    
    # Vitamins
    "multivitamin": {"code": "415053000", "display": "Multivitamin preparation"},
    "vitamin d3": {"code": "415053000", "display": "Vitamin D3 preparation"},
}

# Lab Tests -> LOINC
LAB_TEST_MAPPINGS = {
    # CBC / Hemogram
    "hemoglobin": {"code": "718-7", "display": "Hemoglobin [Mass/volume] in Blood"},
    "haemoglobin": {"code": "718-7", "display": "Hemoglobin [Mass/volume] in Blood"},
    "rbc": {"code": "789-8", "display": "Erythrocytes [#/volume] in Blood"},
    "wbc": {"code": "6690-2", "display": "Leukocytes [#/volume] in Blood"},
    "platelet count": {"code": "777-3", "display": "Platelets [#/volume] in Blood"},
    "pvc": {"code": "4544-3", "display": "Hematocrit [Volume Fraction] of Blood"},
    "mcv": {"code": "787-2", "display": "MCV [Entitic volume] by Automated count"},
    
    # Lipid Profile
    "cholesterol": {"code": "2093-3", "display": "Cholesterol [Mass/volume] in Serum or Plasma"},
    "hdl": {"code": "2085-9", "display": "HDL Cholesterol [Mass/volume] in Serum or Plasma"},
    "ldl": {"code": "13457-7", "display": "LDL Cholesterol [Mass/volume] in Serum or Plasma"},
    "triglycerides": {"code": "2571-8", "display": "Triglycerides [Mass/volume] in Serum or Plasma"},
    
    # Diabetes
    "glucose fasting": {"code": "1558-6", "display": "Fasting Glucose [Mass/volume] in Serum or Plasma"},
    "bsf": {"code": "1558-6", "display": "Fasting Glucose [Mass/volume] in Serum or Plasma"},
    "glucose pp": {"code": "1554-5", "display": "Glucose [Mass/volume] in Serum or Plasma --2 hours post meal"},
    "ppbs": {"code": "1554-5", "display": "Glucose [Mass/volume] in Serum or Plasma --2 hours post meal"},
    "hba1c": {"code": "4548-4", "display": "Hemoglobin A1c/Hemoglobin.total in Blood"},
    
    # Thyroid
    "tsh": {"code": "3016-3", "display": "Thyrotropin [Units/volume] in Serum or Plasma"},
    "t3": {"code": "3022-1", "display": "Triiodothyronine (T3) [Mass/volume] in Serum or Plasma"},
    "t4": {"code": "3024-7", "display": "Thyroxine (T4) [Mass/volume] in Serum or Plasma"},
}

# Units -> UCUM
UNIT_MAPPINGS = {
    "mg/dl": "mg/dL",
    "g/dl": "g/dL",
    "%": "%",
    "mmol/l": "mmol/L",
    "u/l": "U/L",
    "iu/l": "IU/L",
    "million/cumm": "10*6/uL",
    "cells/cumm": "/uL",
    "/cumm": "/uL",
    "fl": "fL",
    "pg": "pg"
}

def get_snomed_code(medicine_name):
    """Fuzzy-ish lookup for medicine names"""
    key = medicine_name.lower().strip()
    # Direct match
    if key in MEDICINE_MAPPINGS:
        return MEDICINE_MAPPINGS[key]
    
    # Partial match (very basic)
    for k, v in MEDICINE_MAPPINGS.items():
        if k in key:
            return v
            
    return {"code": "Unknown", "display": medicine_name}

def get_loinc_code(test_name):
    """Fuzzy-ish lookup for lab tests"""
    key = test_name.lower().strip()
    
    # Direct
    if key in LAB_TEST_MAPPINGS:
        return LAB_TEST_MAPPINGS[key]
        
    # Partial
    for k, v in LAB_TEST_MAPPINGS.items():
        if k in key or key in k: # Bi-directional containment check
            return v
    
    return {"code": "Unknown", "display": test_name}

def get_ucum_unit(unit_str):
    key = unit_str.lower().strip()
    return UNIT_MAPPINGS.get(key, unit_str)
