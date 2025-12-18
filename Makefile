install:
	python -m venv .venv && .venv\Scripts\pip install --upgrade pip && .venv\Scripts\pip install -r requirements.txt

run:
	.venv\Scripts\uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload

test:
	.venv\Scripts\pytest
