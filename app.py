import os
import platform
import tempfile
import cv2
import numpy as np
import pytesseract
import streamlit as st

# --- 1. SYSTEM CONFIGURATION ---
# Streamlit Cloud runs on Linux, but your computer runs Windows.
# This checks your OS so it only looks for the .exe file when you are on Windows.
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# --- 2. UI DESIGN: PAGE SETUP ---
# This sets the browser tab title and makes the app take up the full width of the screen.
st.set_page_config(page_title="OCR Extractor MVP", page_icon="📄", layout="wide")

st.title("📄 Document Text Extractor")
st.write("Upload an image to automatically extract and clean its text.")

# --- 3. UI DESIGN: SIDEBAR (UX Control) ---
# A sidebar gives the user a clean place to change settings without cluttering the main screen.
st.sidebar.header("⚙️ Settings")
psm_mode = st.sidebar.selectbox(
    "Choose Document Layout (PSM):",
    options=[
        "--psm 6 (Uniform Block of Text)", 
        "--psm 4 (Columns & Tables)", 
        "--psm 11 (Find scattered text anywhere)"
    ],
    index=0
)
# Extract just the command part (e.g., "--psm 6") from the dropdown choice
psm_code = psm_mode.split(" ")[0] + " " + psm_mode.split(" ")[1]

# --- 4. UI DESIGN: FILE UPLOADER ---
uploaded_file = st.file_uploader("Upload an Image (PNG, JPG)", type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    # --- 5. IMAGE PROCESSING ---
    # Streamlit uploads files as raw bytes. We convert them so OpenCV can read them.
    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    # Apply your OpenCV Pre-processing pipeline
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    processed = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )

    # --- 6. UI DESIGN: TWO-COLUMN LAYOUT ---
    # Splitting the screen into two columns looks much more professional.
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🖼️ Original Document")
        st.image(uploaded_file, use_container_width=True) # Show the uploaded image
        
        # A dropdown expander so users can see the "behind the scenes" computer vision
        with st.expander("See computer vision processing"):
            st.image(processed, use_container_width=True, caption="Binarized Image")

    with col2:
        st.subheader("📝 Extracted Text")
        
        # A button to trigger the heavy processing
        if st.button("🚀 Run Extraction", type="primary"):
            # A spinner gives the user visual feedback that the app is working
            with st.spinner("Analyzing document..."):
                
                # Save temp file just like in your backend script
                temp_filename = "temp_streamlit_image.png"
                cv2.imwrite(temp_filename, processed)

                try:
                    # Run Tesseract
                    extracted_text = pytesseract.image_to_string(temp_filename, config=psm_code)
                    
                    if extracted_text.strip():
                        # Display text in a scrollable text box
                        st.text_area("Results:", value=extracted_text, height=300)
                        
                        # Add a download button for the user to save the result
                        st.download_button(
                            label="📥 Download Text File",
                            data=extracted_text,
                            file_name="extracted_text.txt",
                            mime="text/plain"
                        )
                    else:
                        st.warning("No text found. Try changing the Layout Setting in the sidebar.")
                except Exception as e:
                    st.error(f"Error: {e}")
                finally:
                    if os.path.exists(temp_filename):
                        os.remove(temp_filename)
                        # --- ADD THIS TO THE BOTTOM OF YOUR APP.PY ---

import streamlit as st
import cv2
import numpy as np
import pytesseract
from pytesseract import Output

with st.sidebar:
    st.header("Got an Error Code?")
    uploaded_file = st.file_uploader("Upload Screenshot", type=["jpg", "png", "jpeg"])

    if uploaded_file is not None:
        # Convert web upload bytes into an OpenCV image
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        # 1. Resize the image (Scales the text up)
        image = cv2.resize(image, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

        # 2. Grayscale Conversion
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 3. Adaptive Thresholding (Separates text from background)
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 21, 2
        )

        # 4. Extract text with confidence scores
        extracted_data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DICT)
        
        valid_words = []
        n_boxes = len(extracted_data['text'])
        
        # 5. Confidence Filter Logic (Accepts only 80% or higher)
        for i in range(n_boxes):
            confidence_score = int(extracted_data['conf'][i])
            word = extracted_data['text'][i].strip()
            
            if confidence_score >= 80 and word:
                valid_words.append(word)
                
        final_text = " ".join(valid_words)
        
        # Display the result
        if final_text:
            st.success("Text Extracted Successfully!")
            st.text_area("Read by Bot:", final_text, height=300)
        else:
            st.error("Could not read text clearly. The image might be too noisy.")