def calculate_field_confidence(value, field_type):
    """
    Estimates confidence for a specific extracted field.
    
    Args:
        value (str): extracted value.
        field_type (str): type of field (drug, strength, etc.)
        
    Returns:
        float: Confidence score (0-100).
    """
    if not value or value == "Unknown":
        return 0.0
        
    # Heuristics
    if field_type == "strength":
        # If it matches standard patterns like "500mg" exactly, high confidence
        if any(unit in value.lower() for unit in ['mg', 'ml', 'g', 'mcg']):
            return 90.0
        return 60.0 # Just a number
        
    if field_type == "frequency":
        if value.upper() in ['OD', 'BD', 'TID', 'QID', 'SOS']:
            return 95.0
        return 70.0
        
    if field_type == "test_value":
        # If it's a valid number, decent confidence
        try:
            float(value)
            return 85.0
        except:
            return 40.0
            
    return 50.0 # Default
