# Car Price Predictor — Flask + React

This project contains a small Flask backend that serves a trained scikit-learn pipeline (saved as `LinearRegressionModel.pkl`) and a minimal React frontend (Vite) that allows entering car details and getting a predicted price.

Repository layout:

- `LinearRegressionModel.pkl`  (your trained pipeline — should be at the repository root)
- `backend/`
  - `app.py`  — Flask API
  - `requirements.txt` — Python dependencies
- `frontend/` — React (Vite) app

Quick start

1. Place the trained model file `LinearRegressionModel.pkl` in the repository root (same level as this README).

Backend (Python)

1. Create a virtual environment and install dependencies:

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r backend\requirements.txt
```

2. Start the Flask server:

```cmd
python backend\app.py
```

The API will be available at http://localhost:5000. Endpoints:
- GET / -> health check
- GET /meta -> optional metadata (categories) for dropdowns
- POST /predict -> make prediction (JSON body)

Frontend (React + Vite)

1. From `frontend` folder, install node deps and run dev server:

```cmd
cd frontend
npm install
npm run dev
```

2. Open the URL shown by Vite (typically http://localhost:5173) and use the form.

Notes & next steps

- If your Flask backend runs on a different host/port, update `API_URL` in `frontend/src/App.jsx`.
- For production, consider adding a Dockerfile, a proper WSGI server (gunicorn) configuration and building the frontend into static files to be served by Flask or a dedicated static host.
- Add input validation and sanitize model inputs.

```
- Even Linear Regression won’t predict your success — you have to train yourself first.
```