# Plant Pathogen Classifier — MVP

A lightweight image-classification prototype that detects whether a plant leaf is Healthy or affected by one of several pathogen classes (Bacteria, Fungi, Pests, Virus). Includes a small Flask web demo to upload a leaf photo, run the saved Keras model, and display per-class probabilities and a Healthy/Not‑Healthy decision.

## Quick start (Windows PowerShell)

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies

```powershell
pip install -r requirements-web.txt
```

3. Run the web demo (recommended without Flask reloader)

```powershell
# option A (direct)
python app.py
# option B (flask CLI)
python -m flask --app app run --host=0.0.0.0 --port=5000 --no-reload
```

4. Open http://127.0.0.1:5000 in your browser and upload a leaf image.

## Notes
- The model input size is 192×192 RGB. The app lazily loads `model.keras` on the first prediction to reduce startup overhead during development.
- Ensure `class_names.txt` contains the labels in the same order used at training (one label per line). The app will auto-detect class folders and write `class_names.txt` if it can.

## Add this project to GitHub (recommended steps)

1. (Optional) If your model file `model.keras` is large, install and initialize Git LFS:

```powershell
# install Git LFS (one-time on your machine)
# Windows: download from https://git-lfs.github.com/ or install via package manager
git lfs install
git lfs track "model.keras"
```

2. Initialize, commit and push (choose A or B below):

A) Using GitHub website

```powershell
cd D:\sem7\pathogen
git init
git add .
git commit -m "Initial commit: Plant Pathogen Classifier MVP"
# create a new empty repo on github.com (click New → create a repository named e.g. plant-pathogen)
# then add the remote and push
git remote add origin https://github.com/<your-username>/plant-pathogen.git
git branch -M main
git push -u origin main
```

B) Using GitHub CLI (`gh`) (one command creates the remote and pushes)

```powershell
cd D:\sem7\pathogen
git init
git add .
git commit -m "Initial commit: Plant Pathogen Classifier MVP"
# create repo and push (interactive or with --public/--private)
gh repo create <your-username>/plant-pathogen --public --source=. --remote=origin --push
```

## Recommended `.gitignore`
Add common Python ignores and avoid committing virtual envs, datasets and checkpoints.

Examples are included in `.gitignore` in this repo.

## Small checklist after pushing
- Verify `class_names.txt` is present and correct.
- If you used Git LFS, confirm `git lfs ls-files` shows `model.keras` tracked.
- Add a short repo description and README on GitHub (the `README.md` will render automatically).

If you want, I can also add a GitHub Actions workflow (CI) that runs a small smoke test: 1) install dependencies, 2) run a quick predict on a tiny sample image to validate API contract. Tell me and I will create it.

---
Friendly tip: don't push large datasets to git; use releases, dataset hosting (Kaggle/Zenodo), or Git LFS.
