"""
Screenshot capture and OCR (Optical Character Recognition).
"""

from PIL import Image, ImageGrab
import pytesseract
from pathlib import Path
from typing import Optional, Tuple
import subprocess


# Configure Tesseract path (Windows default installation)
# User may need to install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if Path(TESSERACT_PATH).exists():
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def capture_screen(save_path: Optional[str] = None) -> Image.Image:
    """
    Capture the entire screen.
    
    Args:
        save_path: Optional path to save screenshot
    
    Returns:
        PIL Image object
    """
    screenshot = ImageGrab.grab()
    
    if save_path:
        screenshot.save(save_path)
        print(f"📸 Screenshot saved to {save_path}")
    
    return screenshot


def ocr_image(image: Image.Image, language: str = "eng") -> str:
    """
    Extract text from an image using OCR.
    
    Args:
        image: PIL Image object
        language: Tesseract language code (default: 'eng')
    
    Returns:
        Extracted text
    """
    try:
        text = pytesseract.image_to_string(image, lang=language)
        return text.strip()
    except pytesseract.TesseractNotFoundError:
        return "❌ Tesseract not found. Install from: https://github.com/UB-Mannheim/tesseract/wiki"
    except Exception as e:
        return f"❌ OCR error: {e}"


def ocr_file(file_path: str, language: str = "eng") -> str:
    """
    Extract text from an image file.
    
    Args:
        file_path: Path to image file
        language: Tesseract language code
    
    Returns:
        Extracted text
    """
    try:
        image = Image.open(file_path)
        return ocr_image(image, language)
    except FileNotFoundError:
        return f"❌ File not found: {file_path}"
    except Exception as e:
        return f"❌ Error reading file: {e}"


def capture_and_ocr(save_path: Optional[str] = None, language: str = "eng") -> Tuple[str, Optional[Image.Image]]:
    """
    Capture screen and extract text in one step.
    
    Args:
        save_path: Optional path to save screenshot
        language: OCR language
    
    Returns:
        Tuple of (extracted_text, screenshot_image)
    """
    screenshot = capture_screen(save_path)
    text = ocr_image(screenshot, language)
    return text, screenshot


def is_tesseract_installed() -> bool:
    """Check if Tesseract is installed and accessible."""
    try:
        pytesseract.get_tesseract_version()
        return True
    except:
        return False


if __name__ == "__main__":
    # Test screenshot and OCR
    if not is_tesseract_installed():
        print("⚠️ Tesseract not installed!")
        print("Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("After installing, update TESSERACT_PATH in this file if needed.")
    else:
        print("✅ Tesseract is installed")
        print("Taking screenshot in 3 seconds...")
        import time
        time.sleep(3)
        
        text, img = capture_and_ocr("test_screenshot.png")
        print("\nExtracted text:")
        print(text[:500])  # First 500 chars
