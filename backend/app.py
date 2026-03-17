"""
Student Buddy - AI Chatbot Backend
Powered by Groq API (Free)

SETUP:
1. pip install flask flask-cors groq PyMuPDF
2. Paste your Groq API key below
3. python app.py
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
import json, os
import fitz  # PyMuPDF for PDF

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ─────────────────────────────────────────
#  PASTE YOUR GROQ API KEY HERE ↓
# ─────────────────────────────────────────
API_KEY = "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"
# ─────────────────────────────────────────

client = Groq(api_key=API_KEY)
MODEL  = "llama-3.3-70b-versatile"

conversation_memory = {}
pdf_context = {}


SYSTEM_PROMPT = """You are Student Buddy, a friendly AI study assistant for students.
Help with explaining concepts, answering questions, study tips, and assignments.
Be encouraging, clear, and concise."""


# ── Chat ──────────────────────────────────────────────────────────────────────
@app.route("/chat", methods=["POST"])
def chat():
    data       = request.get_json()
    message    = data.get("message", "").strip()
    session_id = data.get("session_id", "default")

    if not message:
        return jsonify({"reply": "Please send a message!"})

    if session_id not in conversation_memory:
        conversation_memory[session_id] = []

    history = conversation_memory[session_id]

    system = SYSTEM_PROMPT
    if session_id in pdf_context:
        system += f"\n\nThe student has uploaded a PDF. Here is its content:\n{pdf_context[session_id]}"

    messages = [{"role": "system", "content": system}]
    messages += history[-10:]
    messages.append({"role": "user", "content": message})

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=1024
        )
        reply = response.choices[0].message.content.strip()
    except Exception as e:
        reply = f"Error: {str(e)}"

    history.append({"role": "user",      "content": message})
    history.append({"role": "assistant", "content": reply})

    return jsonify({"reply": reply})


# ── PDF Upload ────────────────────────────────────────────────────────────────
@app.route("/upload", methods=["POST"])
def upload():
    print("Upload request received")
    print("Files:", request.files)
    print("Form:", request.form)

    if "file" not in request.files:
        return jsonify({"status": "error", "message": "No file in request"})

    file       = request.files["file"]
    session_id = request.form.get("session_id", "default")

    print(f"File: {file.filename}, Session: {session_id}")

    if file.filename == "":
        return jsonify({"status": "error", "message": "No file selected"})

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"status": "error", "message": "Only PDF files are supported right now"})

    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)
    print(f"File saved to: {path}")

    try:
        doc  = fitz.open(path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()

        if not text.strip():
            return jsonify({"status": "error", "message": "PDF has no readable text (it may be scanned)"})

        pdf_context[session_id] = text[:5000]
        print(f"PDF extracted: {len(text)} characters")

        return jsonify({
            "status":  "success",
            "message": f"✅ PDF '{file.filename}' uploaded successfully! I've read it. Ask me anything about it."
        })

    except Exception as e:
        print(f"PDF extraction error: {e}")
        return jsonify({"status": "error", "message": f"Could not read PDF: {str(e)}"})


# ── Quiz ──────────────────────────────────────────────────────────────────────
@app.route("/quiz", methods=["POST"])
def generate_quiz():
    data       = request.get_json()
    topic      = data.get("topic", "").strip()
    difficulty = data.get("difficulty", "medium")
    num_q      = data.get("num_questions", 5)

    if not topic:
        return jsonify({"error": "Please provide a topic."})

    prompt = f"""Generate exactly {num_q} multiple choice questions about "{topic}" at {difficulty} difficulty level for students.

Return ONLY a valid JSON array. No markdown, no extra text, no backticks. Exactly this format:
[
  {{
    "question": "Question text here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct": 0,
    "explanation": "Brief explanation of why this answer is correct."
  }}
]

The "correct" field is the 0-based index of the correct option.
Generate exactly {num_q} questions about {topic}."""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "You are a quiz generator. Return only valid JSON arrays. No markdown, no backticks, no extra text whatsoever."},
                {"role": "user",   "content": prompt}
            ],
            max_tokens=2048
        )
        raw = response.choices[0].message.content.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()

        questions = json.loads(raw)
        return jsonify({"questions": questions, "topic": topic})

    except json.JSONDecodeError as e:
        return jsonify({"error": "Could not parse quiz. Try again.", "detail": str(e)})
    except Exception as e:
        return jsonify({"error": f"Error: {str(e)}"})


# ── Health ────────────────────────────────────────────────────────────────────
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running", "model": MODEL})


if __name__ == "__main__":
    print("\n" + "="*45)
    print("  Student Buddy Backend - Running!")
    print("  URL: http://127.0.0.1:5000")
    print("="*45 + "\n")
    if API_KEY == "YOUR_GROQ_API_KEY_HERE":
        print("⚠️  Please paste your Groq API key!\n")
    app.run(debug=True, port=5000, host="0.0.0.0")