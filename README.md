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

## Handling large artifacts (models & sampled data)

- Do NOT commit large binary datasets or model checkpoints directly to Git. Use Git LFS for large files such as `model.keras` or `sampled_data.npz`.
- Example (one-time setup):

```powershell
git lfs install
git lfs track "model.keras"
git add .gitattributes
git commit -m "Track model.keras with Git LFS"
```

If you have already committed a large file, use `git lfs migrate import --include="<path>"` to move it into LFS (this rewrites history).

---

## How to publish to GitHub (short)

1. Create a repository on GitHub (or use `gh repo create`).
2. Add remote and push (let Git prompt for credentials, or configure SSH):

```powershell
git remote add origin https://github.com/<your-username>/Plant_Pathogen_Detection.git
git push -u origin main
```

If GitHub rejects a push due to large files (>100MB), either remove the file(s) from the commit or enable Git LFS as shown above.

---

## Troubleshooting & tips

- If the Flask dev server repeatedly prints TensorFlow reload messages, run with the reloader disabled (`--no-reload`) or `app.run(debug=False, use_reloader=False)` to avoid repeated imports.
- If you see `File exceeds GitHub's file size limit of 100.00 MB` on push, remove the large files from your commit or configure Git LFS.
- If predictions return unexpected labels, verify `class_names.txt` ordering matches the training label order.

---

## CI / smoke tests (recommended)

Consider adding a GitHub Actions workflow that runs on push to:

- install dependencies
- run a lightweight smoke test that calls `/predict` on a tiny example image to ensure the API contract remains intact

I can add a sample `.github/workflows/ci.yml` if you want that scaffolded.

---

## Contribution & license

If you'd like to contribute, open an issue or a pull request. This project is a prototype — choose an appropriate license for your needs (e.g., MIT, Apache-2.0).

---

If you want, I can:

- scaffold a GitHub Actions CI workflow that smoke-tests the API
- add a `Dockerfile` for a containerized demo
- generate a polished `REPORT.md` or slide deck from the notebook results

Tell me which of the above to add next and I'll implement it.

---

Friendly tip: don't push large datasets to git; use releases, dataset hosting (Kaggle/Zenodo), or Git LFS.
