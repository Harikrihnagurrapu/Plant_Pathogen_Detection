# Plant Pathogen Classifier — Simple Web App

This minimal Flask app loads the trained `model.keras` (Keras HDF5/TF SavedModel format) and exposes a web UI and an API endpoint to upload an image and get a predicted class.

Files added

- `app.py` — Flask application (serves HTML and `/predict` API).
- `templates/index.html` — small single-page UI for uploading images.
- `requirements-web.txt` — Python packages needed for the web app.

Quick start (Windows PowerShell)

1. Ensure `model.keras` is in the project folder (d:\sem7\pathogen\model.keras).
2. Create a virtual environment and install deps:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-web.txt
```

3. Run the app:

```powershell
python app.py
```

4. Open http://127.0.0.1:5000 in your browser, upload an image, and predict.

Notes

- Update `CLASS_NAMES` in `app.py` to match your dataset's class labels in order.
- The app resizes images to (192,192) and rescales pixels to [0,1]. Ensure this matches your model preprocessing.
- For production, run under a proper WSGI server (gunicorn/uvicorn) and disable `debug=True`.
