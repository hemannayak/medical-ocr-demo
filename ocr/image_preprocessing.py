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

    # 1. Grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 2. Noise Removal (Blurring slightly to reduce speckles)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # 3. Adaptive Thresholding
    # This keeps text thick and removes shadows/uneven lighting
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )

    # 4. (Optional) Dilation/Erosion to fix broken text
    # kernel = np.ones((1, 1), np.uint8)
    # processed = cv2.dilate(thresh, kernel, iterations=1)
    # processed = cv2.erode(processed, kernel, iterations=1)
    
    processed = thresh

    # Convert back to PIL Image for Pytesseract
    return Image.fromarray(processed)
