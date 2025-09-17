@echo off
REM Activate virtual environment and start uvicorn on 127.0.0.1:8000
if exist .venv\Scripts\activate (
    call .venv\Scripts\activate
    uvicorn main:app --host 127.0.0.1 --port 8000 --reload
) else (
    echo Virtual environment not found. Create it with:
    echo python -m venv .venv
    echo Then activate with: .venv\Scripts\activate
    echo And install dependencies: pip install -r requirements.txt
)
