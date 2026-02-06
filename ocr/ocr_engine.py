import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import numpy as np
import io
from ocr.image_preprocessing import preprocess_image

def extract_text_from_image(image_file, preprocess=True):
    """
    Extracts text and confidence from an image.
    
    Args:
        image_file: File-like object or path.
        preprocess: Boolean to enable OpenCV preprocessing.
        
    Returns:
        dict: {'text': str, 'confidence': float}
    """
    try:
        if isinstance(image_file, (str, bytes, io.BytesIO)):
            image = Image.open(image_file)
        else:
            image = image_file

        if preprocess:
            image = preprocess_image(image)

        # 1. Get raw text with layout preserved (Vital for parsers)
        # --psm 6 is good for sparse blocks, but default (3) is often safer for full docs.
        # Let's try default first, or psm 6 if line structures are simple.
        # For general purpose, removing specific config unless needed.
        text = pytesseract.image_to_string(image)

        # 2. Get data for confidence calculation
        data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
        
        # Calculate average confidence of non-empty words
        confidences = [int(conf) for conf, word in zip(data['conf'], data['text']) if word.strip()]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return {
            'text': text,
            'confidence': round(avg_confidence, 2)
        }
    except Exception as e:
        return {'text': "", 'confidence': 0.0, 'error': str(e)}

def extract_text_from_pdf(pdf_file):
    """
    Extracts text from a PDF file by converting pages to images.
    """
    try:
        doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
        full_text = ""
        total_conf = 0
        page_count = 0
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            # Use higher resolution for OCR (300 DPI approx)
            matrix = fitz.Matrix(3, 3)
            pix = page.get_pixmap(matrix=matrix)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            
            result = extract_text_from_image(img, preprocess=True)
            full_text += result['text'] + "\n"
            total_conf += result['confidence']
            page_count += 1
            
        avg_conf = total_conf / page_count if page_count > 0 else 0
        
        return {
            'text': full_text,
            'confidence': round(avg_conf, 2)
        }
    except Exception as e:
        return {'text': "", 'confidence': 0.0, 'error': str(e)}
