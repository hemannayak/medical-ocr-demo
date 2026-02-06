import re
from nlp.confidence_scoring import calculate_field_confidence

def parse_prescription(text):
    """
    Parses OCR text to extract prescription details and patient info.
    Returns: {'results': [], 'patient_info': {}}
    """
    structured_data = []
    patient_info = {
        "name": "Unknown",
        "age": "N/A",
        "sex": "N/A",
        "ref_by": "N/A"
    }
    
    lines = text.split('\n')
    
    # --- PATIENT INFO EXTRACTION (Heuristic Start) ---
    # Look for Name, Age, Sex in the first few lines
    for i in range(min(len(lines), 10)):
        line = lines[i].strip()
        
        # Name
        if patient_info["name"] == "Unknown":
            name_match = re.search(r'(?:Name|Patient Name|Pt Name|Mr\.|Ms\.|Mrs\.)[\s.:-]+([A-Za-z\s]+)', line, re.IGNORECASE)
            if name_match:
                patient_info["name"] = name_match.group(1).strip()
                
        # Age
        if patient_info["age"] == "N/A":
            age_match = re.search(r'(?:Age|Yrs|Years)[\s.:-]*(\d{1,3})', line, re.IGNORECASE)
            if age_match:
                patient_info["age"] = age_match.group(1).strip()
        
        # Sex
        if patient_info["sex"] == "N/A":
            sex_match = re.search(r'\b(Male|Female|M|F)\b', line, re.IGNORECASE)
            if sex_match:
                val = sex_match.group(1).upper()
                patient_info["sex"] = "Male" if val in ['M', 'MALE'] else "Female"

    # --- MEDICINE PARSING ---
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Regex for Strength
        strength_match = re.search(r'(\d+(\.\d+)?)\s*(mg|g|ml|mcg|tab|cap)?', line, re.IGNORECASE)
        
        # Regex for Frequency
        freq_match = re.search(r'\b(OD|BD|TID|QID|SOS|HS|BBF|PC|AC|1-[0-1]-1|1-\d-\d|\d-\d-\d|once|twice|thrice)\b', line, re.IGNORECASE)
        
        # Regex for Duration
        duration_match = re.search(r'(\d+)\s*(days|weeks|months|yr|years)', line, re.IGNORECASE)
        
        # Identify if line has potential medicine info
        if strength_match or freq_match:
            
            entry = {
                'medicine': "Unknown",
                'strength': "Unknown",
                'frequency': "Unknown",
                'duration': "Unknown",
                'confidence': 50.0
            }
            
            if strength_match:
                 entry['strength'] = strength_match.group(0)
                 # Assume text before strength is med name
                 med_name = line[:strength_match.start()].strip()
                 # Cleanup
                 med_name = re.sub(r'^[\d\.\-\)]+\s*', '', med_name) # Remove bullets
                 entry['medicine'] = med_name if med_name else "Unknown"
            
            elif freq_match:
                 # If no strength but frequency, maybe name is before frequency
                 med_name = line[:freq_match.start()].strip()
                 med_name = re.sub(r'^[\d\.\-\)]+\s*', '', med_name)
                 entry['medicine'] = med_name if med_name else "Unknown"
                 
            if freq_match:
                entry['frequency'] = freq_match.group(0)
                
            if duration_match:
                entry['duration'] = duration_match.group(0)
            
            # Confidence Calculation
            conf = 0
            if entry['medicine'] != "Unknown": conf += 40
            if entry['strength'] != "Unknown": conf += 20
            if entry['frequency'] != "Unknown": conf += 20
            
            entry['confidence'] = conf
            
            if entry['medicine'] != "Unknown" and len(entry['medicine']) > 2:
                 structured_data.append(entry)

    return {
        'results': structured_data,
        'patient_info': patient_info
    }
