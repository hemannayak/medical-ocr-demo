import cv2
import numpy as np
from PIL import Image

def preprocess_image(image):
    """
    Applies advanced preprocessing to an image using OpenCV to improve OCR accuracy.
    
    Steps:
    1. Convert to Grayscale
    2. Remove Noise (Gaussian Blur)
    3. Adaptive Thresholding (Binarization)
    4. Deskewing (not fully implemented here, but placeholder for rotation correction)
    
    Args:
        image (PIL.Image or numpy.ndarray): Input image.
        
    Returns:
        PIL.Image: Preprocessed image ready for OCR.
    """
    # Convert PIL Image to BGR numpy array compatible with OpenCV
    if isinstance(image, Image.Image):
        image = np.array(image)
        # Convert RGB to BGR logic if needed, but usually PIL is RGB, OpenCV assumes BGR for some ops, 
        # but for grayscale conversion it matters less if we use distinct codes.
        # Let's ensure standard BGR format for consistency.
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    # 1. Resize (Upscale) if image is too small
    # Tesseract works best with text height > 30px.
    height, width = image.shape[:2]
    if width < 1500:
        scale_factor = 2
        image = cv2.resize(image, None, fx=scale_factor, fy=scale_factor, interpolation=cv2.INTER_CUBIC)

    # 2. Grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 3. Noise Removal (Minimal)
    # Using median blur to remove salt-and-pepper noise without blurring edges too much
    processed = cv2.medianBlur(gray, 3)

    # NOTE: We are SKIPPING manual Adaptive Thresholding (Binarization)
    # Tesseract 4.0+ (LSTM) handles grayscale images very well.
    # Manual thresholding often causes "jagged" text or degrades quality if lighting is uneven,
    # which users might perceive as "compression" or "low quality".

    # Convert back to PIL Image for Pytesseract
    return Image.fromarray(processed)
