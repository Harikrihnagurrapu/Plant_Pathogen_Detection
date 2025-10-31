git init
git add .
git commit -m "Initial commit: Plant Pathogen Classifier MVP"
git remote add origin https://github.com/<your-username>/plant-pathogen.git
git branch -M main
git push -u origin main
git init
git add .
git commit -m "Initial commit: Plant Pathogen Classifier MVP"

# Plant Pathogen Classifier — MVP

This repository contains a minimal, end-to-end prototype for detecting plant leaf conditions from images. The system classifies images into five categories: Bacteria, Fungi, Healthy, Pests, and Virus. It includes:

- A Keras image-classification model (`model.keras`) for inference
- A Flask-based web demo (`app.py` + `templates/index.html`) to upload images and view predictions
- Convenience utilities and a training notebook (`plant-pathogen.ipynb`) used during development

The demo returns per-class probabilities, the top prediction, and a simple Healthy / Not‑Healthy decision derived from the Healthy class probability.

---

## Quick overview — what this does

- Accepts a single image upload (JPEG/PNG).
- Preprocesses to 192×192 RGB and scales pixels to [0, 1].
- Runs the saved Keras model and returns softmax probabilities for five classes.
- Presents results in a simple UI showing an image preview, top class, confidence, and per-class probability bars.

---

## Quickstart (Windows PowerShell)

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements-web.txt
```

3. Run the web demo (recommended without Flask reloader to avoid TensorFlow double-imports):

```powershell
python app.py
# or
python -m flask --app app run --host=0.0.0.0 --port=5000 --no-reload
```

4. Open the UI at: http://127.0.0.1:5000

Notes:

- First prediction may be slower as the model is lazily loaded on demand.
- If you change `class_names.txt`, restart the server so the updated mapping is picked up.

---

## Project internals (high level)

- Input shape: 192×192 RGB
- Output: softmax probabilities for 5 classes
- Server: Flask app with endpoints:
  - `GET /` — renders the demo UI
  - `POST /predict` — accepts `multipart/form-data` with field `image` and returns JSON with keys: `success`, `class_id`, `class_name`, `confidence`, `probabilities` (sorted), `healthy_probability`, `binary_label_by_threshold`.

---

## Training & model notes

- The included `plant-pathogen.ipynb` demonstrates dataset loading (via `image_dataset_from_directory`), preprocessing, augmentation, model training loops, and evaluation.
- Typical training hyperparameters used during experiments:
  - Image size: 192×192
  - Batch size: 32
  - Optimizer: Adam (lr=1e-3 initial)
  - Loss: categorical_crossentropy
  - Epochs: configurable (20–50 common)
  - Data augmentations: random flip, rotation, brightness/contrast, random crop/zoom
  - Callbacks: EarlyStopping, ReduceLROnPlateau, ModelCheckpoint

If you plan to retrain or fine-tune, prefer transfer learning (MobileNetV2 / EfficientNet-B0) for better accuracy with limited data.

---

