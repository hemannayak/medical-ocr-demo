# Medical Records OCR to Unified Format (V2)

## 📌 Overview
An advanced healthcare data digitization tool that converts **Prescriptions** and **Lab Reports** into **FHIR R4 compliant JSON** and **CSV formats**.

This V2 release adds support for:
- 📸 **Live Camera Capture** (Webcam/Mobile)
- 📄 **PDF Lab Reports** (Direct text/image extraction)
- 🧠 **Advanced Preprocessing** (OpenCV deskewing & denoising)
- 🏥 **Unified Data Output** (ABDM-ready FHIR JSON)

## 🚀 Key Features

| Feature | Description |
|---------|-------------|
| **Dual Input** | Upload files (JPG/PNG/PDF) or use the **Camera** directly. |
| **Record Types** | Dedicated parsers for **Prescriptions** (RegEx/Heuristic) and **Lab Reports** (Table/Layout). |
| **Opencv Power** | Auto-correction of lighting and skew for better OCR on camera images. |
| **Standardization** | Outputs standard **FHIR R4** resources (`MedicationRequest`, `Observation`). |
| **Confidence Scoring** | Grades every extraction field to flag items needing human review. |

## 🛠️ Installation & Usage

1. **Install Dependencies** (Requires `opencv-python-headless` and `pymupdf`):
    ```bash
    pip install -r requirements.txt
    ```

2. **Run the Application**:
    ```bash
    streamlit run app.py
    ```

## 🏗️ Folder Structure
```
medical-records-ocr-to-unified-format/
├── app.py                     # Main Streamlit App
├── ocr/                       # OCR Engines & Image Processing
├── nlp/                       # Parsers for Prescriptions & Lab Reports
├── fhir/                      # FHIR JSON Builders
├── utils/                     # Helper functions
└── sample_inputs/             # Test images/PDFs
```

## ⚠️ Disclaimer
This is a **demonstrator** tool. OCR accuracy depends heavily on image quality and handwriting legibility. **Confidence scores** are estimates; all extracted medical data **MUST** be verified by a human professional before clinical use.
