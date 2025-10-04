import streamlit as st
import os # <-- ADD THIS IMPORT
import pandas as pd
from FileProcessor import batch_extract_from_streamlit
from AIEduTranslate import translate_and_glossary_llm
from OutputGenerator import save_translated_docx, aggregate_glossary_df, generate_glossary_docx
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="EduTranslate", layout="wide")
st.title("📚 EduTranslate: Multilingual Lecture Translator")
st.subheader("Powered by Gemini Pro for high-quality translation and glossary building.")

# Check for API Key
if not os.getenv("GEMINI_API_KEY"):
    st.error("❌ GEMINI_API_KEY not found. Please create a .env file and add your key.")
    st.stop()

# --- User Inputs (Sidebar) ---
with st.sidebar:
    st.header("1. Configuration")
    source_lang = st.text_input("Source Language (e.g., English):", "English")
    target_lang = st.text_input("Target Language (e.g., Spanish):", "Spanish")
    
    st.subheader("2. Upload Lecture Files")
    uploaded_files = st.file_uploader("Upload DOCX/PDF/PPTX files:", 
                                      type=["docx", "pdf", "pptx"], 
                                      accept_multiple_files=True)
    
    process_button = st.button("🚀 Start Translation & Glossary Build")

# --- Main Logic ---
if process_button and uploaded_files:
    st.session_state['all_glossaries'] = []
    
    st.subheader("1. Extracting Text from Files...")
    
    all_text_data = batch_extract_from_streamlit(uploaded_files)
    total_files = len(all_text_data)
    
    if total_files == 0:
        st.warning("No supported text could be extracted from the uploaded files.")
        st.stop()
        
    st.success(f"Successfully extracted text from {total_files} files.")
    
    st.subheader("2. Translating and Extracting Glossary (via Gemini Pro)...")
    progress_bar = st.progress(0)
    
    for i, (filename, text) in enumerate(all_text_data):
        with st.expander(f"Processing: **{filename}**", expanded=True):
            with st.spinner("AI is processing... This may take a moment."):
                translated_text, glossary_list = translate_and_glossary_llm(
                    text, source_lang, target_lang
                )
            
            if translated_text:
                st.session_state['all_glossaries'].append(glossary_list)
                
                # --- START OF FILENAME FIX ---
                # Get the base filename without the original extension
                base_name = os.path.splitext(filename)[0]
                # Create a new filename that ALWAYS ends in .docx
                new_file_name = f"Translated_{base_name}_to_{target_lang}.docx"
                # --- END OF FILENAME FIX ---

                docx_stream = save_translated_docx(filename, translated_text, target_lang)
                st.download_button(
                    label=f"⬇️ Download Translated DOCX: {filename}",
                    data=docx_stream,
                    file_name=new_file_name, # <-- USE THE NEW, CORRECTED FILENAME
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    key=f"docx_{i}"
                )
                st.success(f"✅ Translation complete for **{filename}**.")
            else:
                st.error(f"❌ Failed to translate **{filename}**. Check Gemini API key or file content.")
            
        progress_bar.progress((i + 1) / total_files)

    st.header("🎉 Final Deliverables")
    st.subheader("Master Glossary:")
    
    glossary_df, report, term_count = aggregate_glossary_df(
        st.session_state['all_glossaries']
    )
    
    if glossary_df is not None and not glossary_df.empty:
        st.success(report)
        
        glossary_docx_stream = generate_glossary_docx(glossary_df, target_lang)
        
        st.download_button(
            label="⬇️ Download Master Glossary (Word File)",
            data=glossary_docx_stream,
            file_name=f"EduTranslate_Master_Glossary_to_{target_lang}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        
        st.caption("First 20 Terms (Consistency Check Applied):")
        st.dataframe(glossary_df.head(20))
    else:
        st.warning(report)
        
    st.balloons()
    
elif process_button and not uploaded_files:
    st.warning("Please upload at least one DOCX, PDF, or PPTX file to start the process.")