import streamlit as st
import pandas as pd
import os
from PIL import Image
import base64

# Module Imports
from ocr import ocr_engine
from nlp import prescription_parser, lab_report_parser
from fhir import medication_fhir, observation_fhir
from utils import helpers

# --- PROMPT: UI/UX DESIGN ---
# Premium Medical SaaS Theme
CUSTOM_CSS = """
<style>
    /* Global Settings */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* stApp: Use default Streamlit background, do not override */
    
    /* Header Styling */
    .header-container {
        padding: 2rem 0;
        text-align: center;
    }
    .header-title {
        color: var(--text-color);
        font-weight: 800;
        font-size: 2.5rem;
    }
    .header-subtitle {
        color: var(--text-color); /* Fallback or just opacity */
        opacity: 0.8;
        font-size: 1.1rem;
        margin-top: -10px;
    }

    /* Cards - Adaptive Background */
    .card {
        background-color: var(--secondary-background-color);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
        border: 1px solid rgba(128, 128, 128, 0.2); /* Subtle border for both modes */
    }
    
    /* Input Section Styling */
    .stFileUploader {
        border: 2px dashed var(--primary-color);
        border-radius: 12px;
        padding: 20px;
        background-color: rgba(128, 128, 128, 0.05); /* Very subtle fill */
        text-align: center;
    }
    
    /* Buttons */
    .stButton>button {
        background-color: var(--primary-color);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        width: 100%;
        transition: transform 0.1s ease;
    }
    .stButton>button:hover {
        opacity: 0.9;
        transform: translateY(-1px);
        color: white;
    }
    
    /* Data Tables */
    .stDataFrame {
        border-radius: 8px;
        border: 1px solid rgba(128, 128, 128, 0.2);
    }
    
    /* Patient Info Card */
    .patient-card {
        display: flex;
        align-items: center;
        gap: 20px;
        background: linear-gradient(135deg, var(--primary-color) 0%, #1E40AF 100%);
        color: white;
        padding: 24px;
        border-radius: 16px;
        margin-bottom: 24px;
    }
    .patient-avatar {
        background: rgba(255,255,255,0.2);
        width: 60px;
        height: 60px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background-color: transparent;
        border-bottom: 1px solid rgba(128, 128, 128, 0.2);
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        font-weight: 600;
        color: var(--text-color);
    }
    .stTabs [aria-selected="true"] {
        color: var(--primary-color) !important;
        border-bottom: 2px solid var(--primary-color);
    }
    
</style>
"""

def main():
    st.set_page_config(
        page_title="MediParse Demo",
        layout="centered", # Centered layout for a focused demo
        page_icon="⚕️"
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # --- Header ---
    st.markdown(
        """
        <div class='header-container'>
            <div style='font-size: 60px;'>⚕️</div>
            <div class='header-title'>MediParse</div>
            <div class='header-subtitle'>Intelligent Medical Record Digitization for ABDM</div>
        </div>
        """, 
        unsafe_allow_html=True
    )

    # --- Configuration Card ---
    # We use tabs to switch modes, making it cleaner than a radio button
    st.markdown("### 1. Select Document Type")
    record_type = st.radio("", ["Prescription", "Lab Report"], horizontal=True, label_visibility="collapsed")

    st.markdown("### 2. Upload Document")
    
    # Simple Toggle for Source (Pills)
    input_source = st.radio("Source", ["Upload File", "Camera"], horizontal=True, label_visibility="collapsed")
    
    # Input Logic
    image_to_process = None
    pdf_file = None
    
    # Container for Input
    with st.container():
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        
        if input_source == "Upload File":
            uploaded_file = st.file_uploader("Drag & Drop your file here", type=["jpg", "png", "jpeg", "pdf"])
            if uploaded_file:
                if uploaded_file.type == "application/pdf":
                    pdf_file = uploaded_file
                    st.success("📄 PDF Loaded Successfully")
                else:
                    image_to_process = Image.open(uploaded_file)
                    st.image(image_to_process, caption="Preview", width=400)
                    
        else: # Camera
            camera_image = st.camera_input("Take a clear photo")
            if camera_image:
                image_to_process = Image.open(camera_image)
                st.success("📸 Image Captured")
        
        # Sample Data Logic (Hidden unless empty)
        if not (image_to_process or pdf_file):
            if st.button("Use Sample Lab Report (Demo)"):
                sample_path = os.path.join("sample_inputs", "printed_lab_report.pdf")
                # Fallback to image if PDF missing, but we prefer PDF for this demo scenario if it was the one used before
                # Let's check what exists
                if not os.path.exists(sample_path):
                     # Try the jpg
                     sample_path = os.path.join("sample_inputs", "prescription.jpg") # Renaming this variable broadly
                
                if os.path.exists(sample_path):
                    st.session_state['active_sample'] = sample_path
                    st.session_state['demo_record_type'] = "Lab Report" # Force this mode
                    st.experimental_rerun()
                else:
                    st.error(f"Sample file not found at {sample_path}")
            
        st.markdown("</div>", unsafe_allow_html=True)

    # Check for demo state
    if 'active_sample' in st.session_state and 'demo_record_type' in st.session_state:
         # Override inputs for demo mode
         path = st.session_state['active_sample']
         if path.lower().endswith('.pdf'):
              # Mock a file object for pdf? 
              # Better to open binary
              pdf_file = open(path, "rb") 
              # PDF file object needs to be closed or handled carefully, 
              # but for demo read is fine.
         else:
              image_to_process = Image.open(path)
         
         # Force the radio button visual might be hard without logic, but we can set the processing variable
         record_type = st.session_state['demo_record_type']
         
         # Add a "Clear Demo" button
         if st.button("❌ Clear Demo Data", type="secondary"):
             del st.session_state['active_sample']
             del st.session_state['demo_record_type']
             st.experimental_rerun()

    # --- Action ---
    if image_to_process or pdf_file:
        if st.button("✨ Digitize Information", type="primary"):
            
            with st.spinner("Analyzing document structure and extracting clinical entities..."):
                
                # PROCESSING PIPELINE
                # 1. OCR
                if pdf_file:
                    ocr_result = ocr_engine.extract_text_from_pdf(pdf_file)
                else:
                    ocr_result = ocr_engine.extract_text_from_image(image_to_process, preprocess=True)
                
                raw_text = ocr_result['text']
                overall_confidence = ocr_result['confidence']

                # 2. NLP & FHIR
                structured_data = []
                fhir_json = ""
                patient_info = None
                
                if record_type == "Prescription":
                    structured_data = prescription_parser.parse_prescription(raw_text)
                    fhir_json = medication_fhir.build_medication_request(structured_data)
                    display_cols = ['medicine', 'strength', 'frequency', 'duration', 'confidence']
                else: # Lab Report
                    parsed_result = lab_report_parser.parse_lab_report(raw_text)
                    structured_data = parsed_result['results']
                    patient_info = parsed_result['patient_info']
                    fhir_json = observation_fhir.build_observation(structured_data, patient_info)
                    display_cols = ['test_name', 'value', 'unit', 'reference_range', 'flag', 'confidence']

                st.markdown("---")
                
                # --- CONTROL BAR ---
                # "3. Structured Output" Header
                # Layout: Header | [Confidence Badge] | [Review Logs] [New Scan] [Refresh]
                
                c1, c2, c3, c4, c5 = st.columns([1.5, 1.5, 0.8, 0.8, 0.4])
                with c1:
                     st.subheader("3. Structured Output")
                with c2:
                     # Confidence Badge
                     if overall_confidence > 80:
                         conf_color = "green"
                         conf_label = "High Confidence"
                     elif overall_confidence > 50:
                         conf_color = "orange"
                         conf_label = "Review Needed"
                     else:
                         conf_color = "red"
                         conf_label = "Low (Handwritten?)"
                     
                     st.markdown(
                         f"""
                         <div style='background-color: rgba(0,0,0,0.05); border-radius: 6px; padding: 4px 10px; display: inline-block; border: 1px solid #ddd;'>
                            <span style='font-size: 0.9rem; color: {conf_color}; font-weight: 600;'>{overall_confidence}% {conf_label}</span>
                         </div>
                         """, 
                         unsafe_allow_html=True
                     )
                with c3:
                     show_logs = st.toggle("Review Logs", value=False)
                with c4:
                     if st.button("New Scan", type="secondary"):
                         st.experimental_rerun()
                with c5:
                     if st.button("↺"):
                         st.experimental_rerun()
                
                # --- LOW CONFIDENCE ALERT ---
                if overall_confidence < 60:
                    st.warning(
                        """
                        ⚠️ **Low Confidence Detected (Handwriting?)**  
                        The system detected potential handwriting or low image quality. Accuracy may be reduced.  
                        **Please verify the extracted data below against the original image.**
                        """
                    )

                # --- PATIENT CARD (Only if Lab Report & info found) ---
                if record_type == "Lab Report" and patient_info and patient_info.get('name') != 'Unknown':
                    st.markdown(
                        f"""
                        <div class='patient-card'>
                            <div class='patient-avatar'>👤</div>
                            <div>
                                <div style='font-size: 1.5rem; font-weight: 700;'>{patient_info.get('name')}</div>
                                <div style='opacity: 0.9;'>{patient_info.get('age', 'N/A')} • {patient_info.get('sex', 'N/A')}</div>
                                <div style='font-size: 0.9rem; opacity: 0.8; margin-top: 4px;'>Ref By: {patient_info.get('ref_by', 'N/A')}</div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                # --- RESULTS TABS ---
                # User requested: FHIR JSON, CSV Export, Raw Text
                # We will map these to tabs
                
                tab_labels = ["Structured Data", "FHIR JSON", "CSV Export"]
                if show_logs:
                    tab_labels.append("Raw Text / Logs")
                
                tabs = st.tabs(tab_labels)
                
                # Tab 1: Structured Data (Default View)
                with tabs[0]:
                    if structured_data:
                        st.markdown("<div class='card'>", unsafe_allow_html=True)
                        
                        # Dataframe with styling
                        df = pd.DataFrame(structured_data)
                        
                        def color_coding(val):
                            color = '#fee2e2' if val < 50 else '#dcfce7' 
                            return f'background-color: {color}; color: #1e293b'
                        
                        # Check if columns exist before applying style
                        # If 'confidence' is missing (edge case), simply show
                        if 'confidence' in df.columns:
                            st.dataframe(
                                df[display_cols].style.map(color_coding, subset=['confidence']),
                                use_container_width=True,
                                hide_index=True
                            )
                        else:
                             st.dataframe(df, use_container_width=True)

                        st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        st.warning("⚠️ No structured data extracted. Please try a clearer image.")

                # Tab 2: FHIR JSON
                with tabs[1]:
                    st.markdown("<div class='card'>", unsafe_allow_html=True)
                    st.code(fhir_json, language="json")
                    st.markdown("</div>", unsafe_allow_html=True)

                # Tab 3: CSV Export
                with tabs[2]:
                    st.markdown("<div class='card'>", unsafe_allow_html=True)
                    st.markdown("### Download Data")
                    st.markdown("Export the structured findings for external analysis.")
                    
                    if structured_data:
                        csv = pd.DataFrame(structured_data).to_csv(index=False).encode('utf-8')
                        st.download_button(
                            "📥 Download CSV",
                            csv,
                            f"{record_type}_data.csv",
                            "text/csv",
                            key='dl_csv_tab'
                        )
                        
                        st.markdown("### FHIR Resource")
                        st.download_button(
                            "📥 Download FHIR JSON",
                            fhir_json,
                            "fhir_resource.json",
                            "application/json",
                            key='dl_json_tab'
                        )
                    else:
                        st.info("No data to export.")
                    st.markdown("</div>", unsafe_allow_html=True)

                # Tab 4: Raw Text (Conditional)
                if show_logs:
                    with tabs[3]:
                        st.markdown("<div class='card'>", unsafe_allow_html=True)
                        st.markdown("**System Logs & Raw OCR**")
                        st.text_area("Raw Output", raw_text, height=300)
                        st.audio("https://upload.wikimedia.org/wikipedia/commons/b/b9/Beep09.ogg") # Subtle beep for 'log access' effect? Optional.
                        st.caption(f"Confidence Score: {overall_confidence}%")
                        st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
