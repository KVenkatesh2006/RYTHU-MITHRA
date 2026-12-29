# JARVIS Hackathon MVP

A simple voice-first JARVIS prototype built with Python, Streamlit, and the OpenAI API.

## Setup (Windows PowerShell)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Add your OpenAI API key to `.env`, save it, then run:

```powershell
python -m streamlit run app.py
```

Open http://localhost:8501 if the browser does not open automatically.

API usage is billed separately from a ChatGPT subscription. Keep `.env` private and never share your API key.

JARVIS can answer questions, use optional tools, create/read text files inside `workspace/`, open websites, and take voice input. It does not execute arbitrary shell commands or perform purchases/email sending.
