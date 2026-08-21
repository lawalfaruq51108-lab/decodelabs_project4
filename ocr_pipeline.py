import os
import cv2
import pytesseract

# Point directly to your installed Tesseract executable
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
os.environ['TESSDATA_PREFIX'] = r'C:\Program Files\Tesseract-OCR\tessdata'

def run_ocr_pipeline(image_path):
    # 1. Load the image using OpenCV
    image = cv2.imread(image_path)
    if image is None:
        print(f"Error: Could not load image at '{image_path}'. Check the file path.")
        return

    # 2. Pre-processing pipeline
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred_image = cv2.GaussianBlur(gray_image, (5, 5), 0)
    processed_image = cv2.adaptiveThreshold(
        blurred_image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )

    # 3. Save processed image temporarily to bypass Python subprocess memory bridge issues
    temp_filename = "temp_processed_image.png"
    cv2.imwrite(temp_filename, processed_image)

    # 4. Extract Text safely using the file path string directly
    try:
        print("Running OCR extraction...")
        extracted_text = pytesseract.image_to_string(temp_filename, config='--psm 4')
        print("\n" + "="*40)
        print("      EXTRACTED OCR TEXT RESULTS      ")
        print("="*40 + "\n")
        if extracted_text.strip():
            print(extracted_text)
        else:
            print("No readable text detected in the image.")
        print("\n" + "="*40)
        
    except Exception as e:
        print(f"An error occurred during OCR processing: {e}")
        
    finally:
        # Clean up the temporary file afterwards
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

if __name__ == "__main__":
    # Fixed the double .png.png extension here
    run_ocr_pipeline(r"C:\Users\Faruq\decodelabs projets _4\sample.png.png")