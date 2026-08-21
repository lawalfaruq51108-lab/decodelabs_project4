# OCR Document Extraction Pipeline

A robust Python Optical Character Recognition (OCR) pipeline designed to extract text from documents and images using OpenCV and Tesseract-OCR.

## Features
* **Advanced Image Pre-processing**: Uses OpenCV for grayscale conversion, Gaussian blurring, and adaptive thresholding to clean up document images before reading.
* **Stable Execution**: Utilizes temporary disk-based image processing to bypass memory pipeline errors on Windows systems.
* **Layout Parsing**: Supports configurable Page Segmentation Modes (PSM) to handle standard paragraphs, complex tables, and scattered document text.

## Prerequisites
* Python 3.x
* **Tesseract-OCR for Windows**: This script requires the Tesseract binary to be installed on your system. 
  * Download a stable release (e.g., v5.4.0 or v5.5.0) and install it to the default path: `C:\Program Files\Tesseract-OCR`.

## Installation

1. Clone this repository:
   ```bash
   git clone <https://github.com/lawalfaruq51108-lab/decodelabs_project4>