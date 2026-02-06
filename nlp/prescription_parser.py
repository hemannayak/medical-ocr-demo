import re
from nlp.confidence_scoring import calculate_field_confidence

def parse_prescription(text):
    """
    Parses OCR text to extract prescription details.
    """
    structured_data = []
    
    lines = text.split('\n')
    
    current_entry = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Reuse logic from V1 but refined and creating a list of meds
        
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

    return structured_data
