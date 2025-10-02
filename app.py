import os
import json
import io
import re
import fitz
import docx
import pytesseract
from PIL import Image
import google.generativeai as genai
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

load_dotenv()
# --- OCR CONFIGURATION ---
# For Windows, uncomment and set the path to your Tesseract installation
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# --- CONFIGURATION ---
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

genai.configure(api_key=API_KEY)
app = Flask(__name__)

# --- AI MODEL & SCHEMAS ---
model = genai.GenerativeModel('gemini-2.5-flash', generation_config={"response_mime_type": "application/json"})
# Schemas are defined within the prompt functions to keep them self-contained.

# --- PROMPT DEFINITIONS ---
def get_high_level_prompt(document_text):
    schema = {
        "type": "object",
        "properties": {
            "summary": {"type": "string"},
            "health_score": {"type": "number"},
            "health_score_explanation": {"type": "string"},
            "red_flags": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "description": {"type": "string"},
                        "severity": {"type": "string", "enum": ["High", "Medium", "Low"]}
                    },
                    "required": ["title", "description", "severity"]
                }
            },
            "key_terms": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "term": {"type": "string"},
                        "definition": {"type": "string"}
                    },
                    "required": ["term", "definition"]
                }
            },
            "actionable_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "value": {"type": "string"},
                        "type": {"type": "string", "enum": ["Date", "Payment", "Deadline", "Notice"]}
                    },
                    "required": ["title", "value", "type"]
                }
            },
            "scenario_simulator": {
                "type": "object",
                "properties": {
                    "initial_question": {"type": "string"},
                    "options": {
                        "type": "array",
                        "items": {"type": "string"}
                    }
                },
                "required": ["initial_question", "options"]
            }
        }
    }
    return f"""
    You are a high-level legal analyst. Analyze the following document and provide a high-level summary, scoring, and key points. Do NOT break the document down into individual clauses here.
    The desired JSON structure is: {json.dumps(schema, indent=2)}
    DOCUMENT TEXT:
    ---
    {document_text}
    ---
    Generate the JSON object.
    """

def get_clause_split_prompt(document_text):
    schema = {"type": "object", "properties": {"clauses": {"type": "array", "items": {"type": "string"}}}}
    return f"""
    You are a document structuring AI. Your only task is to read the following document and split it into a granular list of its semantic clauses or distinct legal parts.
    Return a JSON object with a single key, 'clauses', containing an array of these text strings.
    JSON schema: {json.dumps(schema)}
    DOCUMENT TEXT:
    ---
    {document_text}
    ---
    Generate the JSON object.
    """

def get_clause_analysis_prompt(clause_text):
    schema = {"type": "object", "properties": {"clause_title": {"type": "string"}, "simple_explanation": {"type": "string"}, "highlights": {"type": "array", "items": {"type": "object", "properties": {"text_to_highlight": {"type": "string"}, "significance": {"type": "string"}, "risk_level": {"type": "string", "enum": ["High", "Medium", "Low", "None"]}}, "required": ["text_to_highlight", "significance", "risk_level"]}}}, "required": ["clause_title", "simple_explanation", "highlights"]}
    return f"""
    You are a clause-level analyst. Analyze ONLY the following text chunk.
    The desired JSON structure is: {json.dumps(schema, indent=2)}
    Instructions:
    1.  `clause_title`: Give a concise title for this chunk.
    2.  `simple_explanation`: Provide a clear, detailed, user-focused explanation of this specific text.
    3.  `highlights`: Identify key phrases. For each, explain its `significance` and assign a `risk_level`.
    TEXT CHUNK TO ANALYZE:
    ---
    {clause_text}
    ---
    Generate a JSON object that strictly follows the schema.
    """
    
def get_mind_map_prompt(document_text):
    schema = {"type": "object", "properties": {"root_node_name": {"type": "string"}, "children": {"type": "array", "items": {"type": "object", "properties": {"name": {"type": "string"}, "risk_level": {"type": "string", "enum": ["High", "Medium", "Low", "None"]}, "children": {"type": "array", "items": {"$ref": "#/properties/children/items"}}}, "required": ["name", "risk_level"]}}}, "required": ["root_node_name", "children"]}
    return f"""
    You are a structural analyst AI. Your task is to create a hierarchical mind map from the document provided below.
    The final output MUST be a valid JSON object that adheres strictly to this schema:
    {json.dumps(schema, indent=2)}
    Assign a `risk_level` to each node based on its content ('High', 'Medium', 'Low', 'None').
    DOCUMENT TEXT:
    ---
    {document_text}
    ---
    Now, generate the mind map JSON object.
    """

def get_chat_prompt(document_text, question):
    schema = { "type": "object", "properties": { "answer": {"type": "string"}, "source_quote": {"type": "string"}}, "required": ["answer", "source_quote"]}
    return f"""
    You are a conversational legal assistant. Based on the document, answer the user's question.
    The desired JSON structure is: {json.dumps(schema, indent=2)}
    DOCUMENT TEXT: --- {document_text} ---
    USER'S QUESTION: "{question}"
    Generate the JSON object.
    """

def clean_json_response(response_text):
    return response_text.strip().replace('```json', '').replace('```', '').strip()

def extract_text_from_file(file):
    filename = file.filename.lower()
    text = ""
    try:
        if filename.endswith('.pdf'):
            with fitz.open(stream=file.read(), filetype="pdf") as doc:
                for page in doc: text += page.get_text() + "\n"
        elif filename.endswith('.docx'):
            doc = docx.Document(io.BytesIO(file.read()))
            for para in doc.paragraphs: text += para.text + "\n"
        elif filename.endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp')):
            image = Image.open(io.BytesIO(file.read()))
            text = pytesseract.image_to_string(image)
        elif filename.endswith('.txt'):
            text = file.read().decode('utf-8')
        else:
            raise ValueError("Unsupported file type.")
    except Exception as e:
        raise ValueError(f"Could not read file. It may be corrupted. Error: {e}")
    return text

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_document():
    doc_text = ""
    try:
        if 'file' in request.files and request.files['file'].filename:
            doc_text = extract_text_from_file(request.files['file'])
        elif 'document_text' in request.form:
            doc_text = request.form.get('document_text', '').strip()
        
        if not doc_text:
            return jsonify({"error": "No document content provided"}), 400

        # --- HYBRID ANALYSIS ORCHESTRATION ---
        high_level_prompt = get_high_level_prompt(doc_text)
        high_level_response = model.generate_content(high_level_prompt)
        analysis_result = json.loads(clean_json_response(high_level_response.text))

        split_prompt = get_clause_split_prompt(doc_text)
        split_response = model.generate_content(split_prompt)
        split_data = json.loads(clean_json_response(split_response.text))
        clauses_to_analyze = split_data.get("clauses", [])

        interactive_document_clauses = []
        for clause_text in clauses_to_analyze:
            if clause_text.strip():
                try:
                    clause_prompt = get_clause_analysis_prompt(clause_text)
                    clause_response = model.generate_content(clause_prompt)
                    clause_data = json.loads(clean_json_response(clause_response.text))
                    clause_data['clause_text'] = clause_text
                    interactive_document_clauses.append(clause_data)
                except Exception as e:
                    print(f"Skipping a clause due to processing error: {e}")
        
        analysis_result['interactive_document'] = interactive_document_clauses

        # THIS IS THE CORRECTED MIND MAP CALL
        try:
            map_prompt = get_mind_map_prompt(doc_text)
            map_response = model.generate_content(map_prompt) # Use the new, self-contained prompt
            analysis_result['mind_map'] = json.loads(clean_json_response(map_response.text))
        except Exception as e:
            print(f"Could not generate mind map. Error: {e}")
            analysis_result['mind_map'] = {"root_node_name": "Mind Map Generation Failed", "children": []}

        analysis_result['document_text'] = doc_text
        return jsonify(analysis_result)
        
    except ValueError as ve:
         return jsonify({"error": str(ve)}), 400
    except Exception as e:
        print(f"An unexpected error occurred in /analyze: {e}")
        return jsonify({"error": "An internal server error occurred during the main analysis."}), 500

@app.route('/chat', methods=['POST'])
def chat_with_document():
    # This route is correct and unchanged
    doc_text = request.form.get('document_text')
    question = request.form.get('question')
    if not doc_text or not doc_text.strip(): return jsonify({"error": "Document text is missing."}), 400
    if not question or not question.strip(): return jsonify({"error": "Question is missing."}), 400
    try:
        prompt = get_chat_prompt(doc_text, question)
        response = model.generate_content(prompt)
        chat_result = json.loads(clean_json_response(response.text))
        return jsonify(chat_result)
    except Exception as e:
        return jsonify({"error": "An internal error occurred during the chat."}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)