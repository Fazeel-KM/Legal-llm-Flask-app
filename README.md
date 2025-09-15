# LegalMind: Legal LLM Assistant (Flask)

A simple Flask web app that sends user legal queries to a remote LLM API and renders the responses with a clean UI and session-based history.

## Features
- Clean UI with history sidebar
- Recommended rotating question; click to auto-fill and submit
- Session-based query history with Clear History
- Remote inference via configurable API base URL

## Project Structure
```
llm_app/
├─ app.py                 # Frontend Flask app (UI + calls remote LLM API)
├─ withrag.py             # Backend LLM logic (run on Colab with GPU, expose as API)
├─ combined_acts_rules_final.json  # Knowledge
├─ mistral_legal_lora.zip # Fine-tuned LoRA 
├─ requirements.txt       # Python deps
├─ templates/
│  └─ index.html          # Main page template
├─ static/
│  └─ style.css           # Styles
└─ README.md
```

## Prerequisites
- Python 3.10+
- pip
- Colab GPU (recommended) for running the backend `withrag.py`

## Setup (Frontend)
```bash
# 1) Create and activate a virtualenv (recommended)
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1

# 2) Install dependencies
pip install -r requirements.txt
```

## Configuration (Connect Frontend to Backend)
Set your backend base URL in `app.py`:
```python
api_url = "https://YOUR_PUBLIC_BACKEND_BASE/"  # e.g., https://xxxx-xx-xx-xx.ngrok-free.app/
REMOTE_API_URL = api_url + "generate"
```
Expected backend contract:
- Request JSON: `{ "query": "<user question>" }`
- Response JSON: `{ "response": "<answer text>" }`

## Run (Frontend)
```bash
python app.py
```
Open `http://127.0.0.1:5000/`.

## Backend LLM (Colab) – Run `withrag.py` as an API
Recommended to run the LLM backend on Google Colab with GPU and expose a small Flask API.

1) In Colab (GPU runtime), upload this project folder or at least `withrag.py` and any required model/data files.
2) Install minimal deps for serving:
```python
!pip install flask flask-cors sentence-transformers torch pyngrok
```
3) In a new cell, create the API server by importing `generate_response` from `withrag.py` and exposing `/generate`:
```python
from flask import Flask, request, jsonify
from flask_cors import CORS
from pyngrok import ngrok

# Import your backend generate_response from withrag.py
from withrag import generate_response

app = Flask(__name__)
CORS(app)

@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json(force=True) or {}
    user_query = data.get("query", "")
    if not user_query:
        return jsonify({"response": "Query is required."}), 400
    try:
        answer = generate_response(user_query)
        return jsonify({"response": answer})
    except Exception as e:
        return jsonify({"response": f"Error: {str(e)}"}), 500

# Expose via ngrok
public_url = ngrok.connect(5000, bind_tls=True).public_url
print("Public URL:", public_url)
app.run(host="0.0.0.0", port=5000)
```
4) Copy the printed `Public URL` and paste it into `api_url` in `app.py`, ensuring it ends with a trailing slash, e.g. `https://xxxx-xx-xx-xx.ngrok-free.app/`.
5) Refresh the frontend; queries will be forwarded to Colab.

Notes:
- Ensure `withrag.py` can import and initialize its model on GPU.
- If you use large LoRA/model artifacts, mount Google Drive or download them within Colab.
- Alternatives to ngrok: Cloudflare Tunnel, Colab’s own proxy, or hosting the backend on a GPU VM.

## Deployment
- For production, run the frontend behind a reverse proxy and use a proper WSGI server.
- Keep `app.secret_key` secure.
- For the backend, prefer a persistent GPU host instead of transient Colab.

## GitHub
Initialize and push (replace placeholders with your repo URL):
```bash
git init
git add .
git commit -m "Initial commit: LegalMind Flask app"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

## License
Add your preferred license (MIT, Apache-2.0, etc.).
