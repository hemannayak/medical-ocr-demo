import base64
import pandas as pd
import json
import os
from datetime import datetime

def load_image_as_base64(image_path):
    """
    Reads an image file and encodes it as base64 string.
    """
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def save_json(data, folder="output", filename=None):
    """
    Saves a dictionary as a JSON file.
    """
    if not os.path.exists(folder):
        os.makedirs(folder)
    
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output_{timestamp}.json"
        
    path = os.path.join(folder, filename)
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)
    return path

def save_csv(data_dict, folder="output", filename=None):
    """
    Saves a dictionary (flattened) as a CSV file.
    """
    if not os.path.exists(folder):
        os.makedirs(folder)
        
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output_{timestamp}.csv"
        
    path = os.path.join(folder, filename)
    
    # Check if data_dict is a single dict or list of dicts
    if isinstance(data_dict, dict):
        df = pd.DataFrame([data_dict])
    else:
        df = pd.DataFrame(data_dict)
        
    df.to_csv(path, index=False)
    return path
