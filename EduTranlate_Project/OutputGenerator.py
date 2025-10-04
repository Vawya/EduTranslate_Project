import pandas as pd
from docx import Document
import io

def save_translated_docx(filename, translated_text, target_lang):
    """
    Saves the translated text into a new DOCX file in memory.
    """
    doc = Document()
    doc.add_heading(f"EduTranslate Translation ({target_lang})", level=1)
    doc.add_heading(f"Source File: {filename}", level=3)
    
    # Split the translated text by double newline to approximate paragraphs
    paragraphs = translated_text.split('\n\n')
    
    for para in paragraphs:
        if para.strip():
            doc.add_paragraph(para.strip())
            
    # Save the DOCX to a BytesIO object for Streamlit download
    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    return file_stream

def aggregate_glossary_df(all_glossaries):
    """
    Aggregates all glossary lists, checks for consistency, 
    and returns a clean DataFrame.
    """
    df_list = []
    for file_glossary in all_glossaries:
        if isinstance(file_glossary, list) and file_glossary and isinstance(file_glossary[0], dict):
            df_list.append(pd.DataFrame(file_glossary))
    
    if not df_list:
        return None, "No terms found to build the glossary.", 0

    raw_df = pd.concat(df_list, ignore_index=True)
    
    # --- Consistency Check and Deduplication ---
    # Group by the source term. For multiple translations, take the most common one.
    consistency_check = raw_df.groupby('term')['translation'].agg(
        lambda x: x.mode()[0] if not x.empty else 'N/A'
    ).reset_index()
    
    consistency_check.columns = ['Source Term', 'Preferred Translation']
    
    term_count = len(consistency_check)
    report = f"Glossary created. Total unique terms: {term_count}. Quality check complete."
    return consistency_check, report, term_count

def generate_glossary_docx(glossary_df, target_lang):
    """
    Takes a glossary DataFrame and generates a DOCX file in memory.
    """
    doc = Document()
    doc.add_heading(f"EduTranslate Master Glossary ({target_lang})", level=1)
    doc.add_paragraph(
        "This glossary contains all unique academic terms identified across the processed documents. "
        "A consistency check has been applied to ensure each term has a single, preferred translation."
    )
    
    # Add a table with headers
    try:
        table = doc.add_table(rows=1, cols=2)
        table.style = 'Table Grid'
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Source Term'
        hdr_cells[1].text = 'Preferred Translation'
        
        # Add the data from the DataFrame to the table
        for index, row in glossary_df.iterrows():
            row_cells = table.add_row().cells
            row_cells[0].text = str(row['Source Term'])
            row_cells[1].text = str(row['Preferred Translation'])
            
    except Exception as e:
        doc.add_paragraph(f"Error creating table: {e}")
        doc.add_paragraph("Data might be incomplete.")

    # Save to a BytesIO stream for download
    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    return file_stream