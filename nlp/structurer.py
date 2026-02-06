import re

def structure_text(text):
    """
    Parses raw text to extract medical information using regex & rule-based logic.
    
    Args:
        text (str): Raw text from OCR.
        
    Returns:
        dict: valid structured data or empty dict/None if failed.
    """
    structured_data = {}
    
    # 1. Extract Medicine Name (Heuristic: Look for common letters/keywords or capitalized words at start of lines)
    # This is a simplifed demo approach.
    # Looking for lines that might contain medicine info.
    
    lines = text.split('\n')
    
    # Placeholder patterns - in a real app these would be much more robust
    # Match: Name Strength
    # Example: Amoxicillin 500mg
    
    files = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Regex for Strength (e.g., 500mg, 10 mg, 75 (assuming mg implied if distinct))
        # Added support for just numbers if they look like strength (2-4 digits usually, or double digits)
        strength_match = re.search(r'(\d+(\.\d+)?)\s*(mg|g|ml|mcg|tab|cap)?', line, re.IGNORECASE)
        
        # Regex for Frequency (e.g., OD, BD, TID, 1-0-1, 1-2-2)
        # Matches: 1-0-1, 1-2-2, OD, BD, bis die, etc.
        freq_match = re.search(r'\b(OD|BD|TID|QID|SOS|HS|BBF|PC|AC|1-[0-1]-1|1-\d-\d|\d-\d-\d|once|twice|thrice)\b', line, re.IGNORECASE)
        
        # Regex for Duration (e.g., 5 days, 1 week)
        duration_match = re.search(r'(\d+)\s*(days|weeks|months|yr|years)', line, re.IGNORECASE)

        if strength_match and (strength_match.group(2) or len(strength_match.group(1)) > 1):
            # We match if there is a unit OR if the number is > 1 digit (avoid matching single numbers like '1' as strength erroneously)
            strength = strength_match.group(0).strip()
            
            # If no unit found in the match but we decided it's a strength (e.g. '75'), default to mg? 
            # For now, we keep it as extracted.
            
            med_name_end = strength_match.start()
            med_name = line[:med_name_end].strip()
            
            # Clean up medicine name (remove leading numbers/bullets)
            med_name = re.sub(r'^[\d\.\-\)]+\s*', '', med_name)
            
            structured_data['medicine'] = med_name
            structured_data['strength'] = strength
            
            if freq_match:
                structured_data['frequency'] = freq_match.group(0)
            else:
                structured_data['frequency'] = "Not specified"
                
            if duration_match:
                structured_data['duration'] = duration_match.group(0)
            else:
                structured_data['duration'] = "Not specified"
                
            # For this demo, we pick the first valid confident match
            break
            
    if not structured_data:
        # Fallback / Empty return
        return {
            "medicine": "Unknown",
            "strength": "Unknown",
            "frequency": "Unknown",
            "duration": "Unknown"
        }
        
    return structured_data
