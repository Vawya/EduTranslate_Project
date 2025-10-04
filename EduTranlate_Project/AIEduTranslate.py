import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv() 

# Initialize the Gemini client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Please check your .env file.")
client = genai.Client(api_key=GEMINI_API_KEY)
LLM_MODEL = "gemini-2.5-pro" # Excellent for structured, high-quality translation

# --- JSON Schema Definitions for Structured Output ---
GLOSSARY_SCHEMA = types.Schema(
    type=types.Type.ARRAY,
    items=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "term": types.Schema(type=types.Type.STRING, description="The core academic term from the source text."),
            "translation": types.Schema(type=types.Type.STRING, description="The accurate translation of the term into the target language."),
        },
        required=["term", "translation"]
    ),
)

TRANSLATION_OUTPUT_SCHEMA = types.Schema(
    type=types.Type.OBJECT,
    properties={
        "translation": types.Schema(type=types.Type.STRING, description="The complete translated text, preserving original structure and paragraph breaks."),
        "glossary": GLOSSARY_SCHEMA,
    },
    required=["translation", "glossary"]
)

def translate_and_glossary_llm(source_text, source_lang, target_lang):
    """
    Translates text and extracts a structured glossary using a single Gemini Pro call.
    """
    system_prompt = f"""
    You are an expert multilingual academic translator. Your task is two-fold:
    1. Translate the provided lecture text from {source_lang} to {target_lang}. Preserve the original text structure (paragraphs, headings) exactly using Markdown or plaintext formatting.
    2. From the *source* text, identify all core academic terms, concepts, and technical vocabulary relevant to a university course.
    
    Provide the output as a single JSON object that strictly adheres to the provided schema. DO NOT include any introductory or explanatory text outside of the JSON object.
    """
    
    try:
        response = client.models.generate_content(
            model=LLM_MODEL,
            contents=[
                {"role": "user", "parts": [{"text": system_prompt}, {"text": f"Source Text:\n\n{source_text}"}]},
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TRANSLATION_OUTPUT_SCHEMA,
                temperature=0.1,
            ),
        )
        
        # The response.text is a JSON string due to response_mime_type
        llm_output = json.loads(response.text)
        return llm_output.get('translation', ''), llm_output.get('glossary', [])

    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "", []