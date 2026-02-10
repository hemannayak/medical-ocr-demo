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

    # 3. Noise Removal & Thresholding
    # Gaussian Blur to remove noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Adaptive Thresholding (Better for varying lighting conditions)
    # This creates a binary image (black text on white background)
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )

    # Optional: Morphological operations to remove small noise or connect broken text
    # kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    # processed = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
    
    # Check if image is inverted (white text on black background) - simpler check
    # If majority of pixels are black (0), it might need inversion for Tesseract which prefers black text on white
    # Tesseract 4+ often handles this automatically, but enforcing standard can help.
    # For now, let's stick to the threshold result which usually gives black text on white if the source was standard document.
    
    return Image.fromarray(thresh)
