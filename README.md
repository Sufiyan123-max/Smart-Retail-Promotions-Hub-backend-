# Backend + Infra Project

This repository contains a minimal Python FastAPI backend and an `infra/` folder for infrastructure configuration.

Quick setup (Windows, cmd.exe):

1. Open a Command Prompt in the project root (`c:\Users\sifiy\OneDrive\Desktop\backend`).
2. Create a Python virtual environment and activate it:

   python -m venv .venv
   .venv\Scripts\activate

3. Install dependencies:

   pip install fastapi uvicorn

4. Run the server:

   uvicorn main:app --host 127.0.0.1 --port 8000 --reload

Files:
- `main.py` — minimal FastAPI app.
- `.gitignore` — common Python/FastAPI ignores.
- `infra/` — placeholder for infra code (IaC, configs, etc.).

Notes:
- This README assumes you have Python installed and available on PATH.
- On non-Windows systems, adjust activation commands accordingly.
